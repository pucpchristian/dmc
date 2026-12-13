# Arquitectura del Módulo de Asistencia Omnicanal

Este documento describe la arquitectura **implementada** en el MVP. La arquitectura objetivo de
producción (NestJS, PostgreSQL, Redis/BullMQ, KMS, App nativa) está en
`docs/requerimientos/07-arquitecture.md`; la tabla del final muestra cómo se corresponde cada pieza.

## Contexto C4

```mermaid
flowchart LR
    supervisor[Supervisor de Ronda] -->|Marca asistencia con rostro y GPS| sistema[Módulo de Asistencia Omnicanal]
    admin[Administrador de Operaciones] -->|Monitorea el mapa GPS con enlace firmado| sistema
    dpo[DPO / Titular de datos] -->|Consentimiento y derechos ARCO| sistema
    zk[Relojes ZKTeco] -->|ADMS Push| sistema
    desarrollador[Desarrollador] -->|Dirige| agente[Agente IA]
    agente -->|Consulta y opera vía MCP| sistema
```

## Contenedores C4

```mermaid
flowchart LR
    pantalla[Pantalla Streamlit<br/>mapa, simulador de App, ARCO] -->|HTTP JSON + Bearer| api
    zk[Relojes ZKTeco] -->|POST /api/adms/push| api
    subgraph api[API FastAPI - monolito modular]
        maestros[Maestros<br/>sedes, trabajadores]
        asistencia[Asistencia<br/>supervisor, marcación]
        monitoreo[Monitoreo<br/>dashboard, auditoría]
        cumplimiento[Cumplimiento<br/>ARCO, retención]
        integracion[Integración<br/>ZKTeco ADMS]
    end
    api -->|Lee y escribe| sqlite[(SQLite<br/>audit_logs solo inserción)]
    job[scripts/apply_retention.py] -->|Crypto-shred vencido| sqlite
    agente[Agente IA] -->|Usa| mcp[Servidores MCP]
    mcp -->|Solo lectura| sqlite
    mcp -->|Escrituras| api
    mcp -->|Búsqueda semántica| chroma[(Chroma + Ollama)]
```

## Componentes de la API

| Módulo | Responsabilidad | Reglas |
|---|---|---|
| `app/geofence.py` | Haversine (R = 6 371 000 m), epsilon 0.01 m, precisión > 25 m = incierta | RN-002, RN-017, RN-017-A |
| `app/biometrics.py` | Umbrales de prueba de vida y match 1:1, similitud coseno, AES-256-GCM | RN-001A/B/C, RN-009 |
| `app/security.py` | Tokens HMAC ≤ 12 h, PIN PBKDF2, `consent_hash`, `worker_hash`, máscaras | RN-007, M-10, RN-030, RN-033-D |
| `app/audit.py` | Inserción en el log inmutable; `reject` audita y responde el error | PRINCIPIO-009, RN-016 |
| `app/sites.py` | Sedes con coordenadas WGS84 y radio por defecto de 50 m | RN-010 |
| `app/workers.py` | Alta, consentimiento, enrolamiento cifrado y revocación | RN-030, RN-036 |
| `app/supervisors.py` | Sesión del supervisor: PIN + biometría + dispositivo primario | M-10, RN-012 |
| `app/attendance.py` | Marcación móvil y aprobación manual | M-01…M-04, RN-003, RN-006, RN-019 |
| `app/dashboard.py` | Marcaciones con pin verde/rojo/ámbar y filtros | RN-007, RN-008, RN-013 |
| `app/compliance.py` | OTP, ARCO con verificación de identidad y retención | RN-031…RN-037 |
| `app/zkteco.py` | ADMS Push con 413/429, desduplicación y latido | RN-011, RN-011-A/B, RN-018 |

## Secuencia de una marcación móvil

```mermaid
sequenceDiagram
    autonumber
    actor Supervisor
    participant App as Pantalla (simulador App)
    participant API as API FastAPI
    participant DB as SQLite
    Supervisor->>App: PIN + biometría del dispositivo
    App->>API: POST /api/supervisors/session (X-Device-UUID)
    API->>DB: valida PIN (PBKDF2) y dispositivo primario AUTHORIZED
    API-->>App: session_token (12 h, ligado al dispositivo)
    Supervisor->>App: Captura rostro + gesto + GPS
    App->>API: POST /api/attendance/mark
    alt Fraude (mock, root, jailbreak, liveness, match)
        API->>DB: audit_logs (FAKE_LOCATION_DETECTED, ...)
        API-->>App: 422
    else Marcación válida
        API->>API: idempotencia 60 s, Haversine + epsilon, vigencia 72 h
        API->>DB: attendance_events + audit_logs (una transacción)
        API-->>App: 201 geofence_status, sync_status
    end
```

## Modelo de datos

```mermaid
erDiagram
    TENANTS ||--o{ SITES : posee
    TENANTS ||--o{ WORKERS : emplea
    TENANTS ||--o{ AUDIT_LOGS : registra
    SITES ||--o{ WORKERS : asigna
    SITES ||--o{ ZKTECO_DEVICES : instala
    WORKERS ||--o{ CONSENTS : firma
    WORKERS ||--o| ENCRYPTION_KEYS : cifra
    WORKERS ||--o{ ATTENDANCE_EVENTS : genera
    SITES ||--o{ ATTENDANCE_EVENTS : valida
    SUPERVISORS ||--|| DEVICES : vincula
    WORKERS ||--o{ ARCO_REQUESTS : ejerce
```

## Correspondencia con la arquitectura objetivo

| Arquitectura objetivo (07-arquitecture.md) | MVP implementado | Motivo |
|---|---|---|
| App móvil React Native con SDK biométrico | Pestaña "Marcación en campo" de Streamlit que envía los resultados del SDK | El curso no cubre desarrollo móvil; la API recibe el mismo contrato |
| NestJS / Fastify | FastAPI | Stack del curso (ADR 0001) |
| PostgreSQL + PostGIS + pg_trgm | SQLite + Haversine en Python | Sin servidor que instalar (ADR 0001) |
| Redis / BullMQ | `BackgroundTasks` de FastAPI | Mismo desacople de respuesta/procesamiento, sin infraestructura |
| Cloud KMS / Vault | Tabla `encryption_keys` (KMS simulado) | ADR 0002 |
| `audit_logs` de solo inserción | Triggers SQLite que abortan UPDATE/DELETE | ADR 0003 |
| JWT de entorno para el dashboard | Token HMAC-SHA256 propio | ADR 0004 |
| Servidor NTP | Reloj UTC del servidor (`app/clock.py`) | Se documenta como simulación |
| TLS 1.3 | Fuera del MVP local; se exige en el despliegue | Depende del proxy de producción |
