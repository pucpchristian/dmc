# Arquitectura Técnica — Proyecto RH

**Fecha:** 08/11/2026  
**Estado:** Borrador pendiente de aprobación humana  
**Documentos relacionados:** `00-constitucion.md`, `01-project-brief.md`, `02-alcance.md`, `03-reglas-de-negocio.md`, `05-preguntas-abiertas.md`, `06-user-stories.md`

> **Notas de lectura**
> - Como `05-preguntas-abiertas.md` no trae decisiones respondidas, las decisiones que dependen de una pregunta abierta (PREG-XX) se registran como **ADR en estado PROPUESTA**, con alternativas. Las historias BLOQUEADAS se diseñan solo a nivel de interfaz y figuran como **PENDIENTE**.
> - Toda librería o servicio fuera de React, Express y PostgreSQL se marca **REQUIERE ADR APROBADO** (PRINCIPIO-002). Este documento no da ninguna por decidida.
> - No se incluyen parámetros legales. Los valores de montos de los ejemplos son ilustrativos y proceden de las reglas RN, que deben validarse con un contador o abogado laboral (PRINCIPIO-009). Todos los datos de ejemplo son ficticios.

---

## 1. Overview del sistema

### 1.1 Descripción
RH es un sistema multiempresa de gestión de recursos humanos para empresas privadas pequeñas del Perú. Reúne en una PWA el back-office de RRHH (legajo, planilla, boletas, archivos de SUNAT, vacaciones y beneficios) y el autoservicio del empleado. Una API REST en Node.js sobre una base PostgreSQL, alojada en un VPS de un datacenter de Lima, aplica las reglas laborales y toda decisión que afecte derechos del trabajador exige confirmación humana registrada. Cada empresa cliente opera con datos aislados, cifrados y auditados.

### 1.2 Diagrama de alto nivel (descripción textual)
Las personas usuarias (administrador de RRHH, contador, jefe directo y empleado) acceden con un navegador a la **PWA**, que habla únicamente con la **API REST** mediante HTTPS con TLS 1.3. La API es un monolito modular: un núcleo de acceso valida el token y fija la empresa activa, y los módulos de legajo, planilla y beneficios, y archivos SUNAT atienden las operaciones. Todos los módulos usan el servicio de cifrado para los campos protegidos y el servicio de auditoría para registrar lecturas de datos sensibles y decisiones humanas, y persisten en **PostgreSQL** con una conexión también protegida por TLS. Todo el conjunto corre en el VPS de Lima y no envía datos a servicios externos.

```mermaid
flowchart LR
    U["Usuario: RRHH, contador, jefe directo, empleado"] -->|"HTTPS TLS 1.3"| P["C-01 PWA React"]
    P -->|"REST JSON con token"| N["C-02 Núcleo de acceso"]
    subgraph VPS["VPS en datacenter de Lima"]
        N --> L["C-03 Legajo"]
        N --> B["C-04 Planilla y beneficios"]
        N --> S["C-05 Archivos SUNAT"]
        L --> K["C-07 Cifrado y claves"]
        B --> K
        S --> K
        L --> A["C-06 Auditoría y decisiones"]
        B --> A
        S --> A
        L --> D[("C-08 PostgreSQL 16")]
        B --> D
        S --> D
        A --> D
    end
```

### 1.3 Principios de diseño

| Principio de diseño | Origen en la constitución |
| :--- | :--- |
| Stack fijo: React 18+ como PWA, Node.js 20+ con Express y PostgreSQL 16+; cualquier cambio exige ADR aprobado. | PRINCIPIO-002 |
| Aislamiento multiempresa por diseño: `empresa_id` en cada tabla, tomado siempre del token y nunca de un parámetro. | PRINCIPIO-011 |
| Cifrado AES-256 en reposo para datos personales y sensibles, TLS 1.3 en todo tránsito, y auditoría de lecturas sensibles. | PRINCIPIO-004 |
| Ninguna decisión sobre derechos del trabajador sin confirmación humana registrada con usuario, fecha y justificación. | PRINCIPIO-006 |
| Ningún dato de empleados sale a servicios de terceros; todo se procesa en el VPS de Lima. | PRINCIPIO-003, PRINCIPIO-007 |
| Acciones destructivas o exportaciones masivas solo con confirmación humana; ante una inconsistencia, el proceso se detiene y alerta. | PRINCIPIO-008 |
| Cada regla de negocio tiene un test unitario; cobertura mínima de 80 % en reglas y 60 % general. | PRINCIPIO-009 |
| Localización peruana: soles, `DD/MM/AAAA`, `America/Lima`, punto decimal y coma de miles. | PRINCIPIO-010 |
| Nombres de tablas, campos, rutas, variables y comentarios en español latinoamericano neutro. | PRINCIPIO-001 |
| Contratos de API compatibles con OpenAPI y decisiones registradas como ADR en Markdown. | PRINCIPIO-012 |
| Interfaces accesibles WCAG 2.1 AA con navegación completa por teclado. | PRINCIPIO-005 |

---

## 2. Componentes principales

### 2.1 Catálogo de componentes

| ID | Componente | Responsabilidad | Tecnología | HUs que implementa |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | PWA del cliente | Presentar las pantallas de back-office y de autoservicio, con formato peruano y accesibilidad AA. | React 18+ (PWA) | HU-001 a HU-028 (capa de interfaz) |
| C-02 | Núcleo de acceso y contexto de empresa | Autenticar, bloquear tras intentos fallidos, fijar la empresa activa desde el token y validar el rol en cada petición. | Node.js 20+ con Express | HU-001, HU-002, HU-003, HU-004 |
| C-03 | Módulo de legajo | Gestionar empleados, régimen, remuneración mensual, eliminación confirmada e importación desde Excel. | Node.js 20+ con Express | HU-005, HU-006, HU-007, HU-008, HU-009, HU-027 |
| C-04 | Módulo de planilla y beneficios | Calcular planilla, cerrarla con confirmación, generar boletas y gestionar vacaciones, gratificaciones, CTS y asistencia. | Node.js 20+ con Express | HU-010 a HU-015, HU-019 a HU-026, HU-028 |
| C-05 | Módulo de archivos SUNAT | Generar los archivos planos de T-Registro y PLAME con el layout vigente, tras validar documentos y obtener aprobación humana. | Node.js 20+ con Express | HU-016, HU-017, HU-018 |
| C-06 | Servicio de auditoría y decisiones humanas | Registrar lecturas de datos sensibles y decisiones humanas en tablas de solo inserción. | Node.js 20+ con Express y PostgreSQL | HU-011, HU-017, HU-021, HU-022, HU-025, HU-028 y RT-03 |
| C-07 | Servicio de cifrado y claves | Cifrar y descifrar los campos protegidos con AES-256 y custodiar las claves. | Módulo `crypto` de Node.js (incluido en la plataforma); modelo de claves en PREG-13 | HU-005, HU-006, HU-008 y todo campo protegido |
| C-08 | Base de datos | Persistir los datos con `empresa_id` obligatorio y restricciones de integridad. | PostgreSQL 16+ | Todas |
| C-09 | Infraestructura de despliegue | Alojar los componentes en un VPS de Lima, terminar TLS 1.3 y mantener respaldos cifrados. | VPS en datacenter de Lima (proveedor por definir) | Todas (no funcional) |

### 2.2 Interfaces entre componentes

| Origen | Destino | Interfaz |
| :--- | :--- | :--- |
| C-01 PWA | C-02 Núcleo | HTTPS con TLS 1.3; REST con JSON; cabecera `Authorization: Bearer <token>`. |
| C-02 Núcleo | C-03, C-04, C-05 | Llamadas en proceso con el contexto `{usuario_id, empresa_id, roles}` ya validado. |
| C-03, C-04, C-05 | C-07 Cifrado | Llamadas en proceso para cifrar antes de guardar y descifrar al leer. |
| C-03, C-04, C-05 | C-06 Auditoría | Llamadas en proceso que registran cada lectura sensible y cada decisión humana. |
| C-03, C-04, C-05, C-06 | C-08 PostgreSQL | Consultas SQL nativas sobre conexión TLS; toda consulta incluye `empresa_id`. |
| C-05 Archivos SUNAT | C-04 Planilla | Lectura de la planilla cerrada para armar el archivo. |
| C-04 Planilla | C-03 Legajo | Lectura de empleados, régimen y remuneración. |

No hay llamadas salientes a servicios externos. Los componentes C-03 a C-07 forman un monolito modular desplegado como un solo proceso (ADR-0002).

---

## 3. Modelo de datos

### 3.1 Convenciones
- Todas las tablas usan `id bigint generated always as identity` como clave primaria y `creado_en timestamptz not null` con zona horaria `America/Lima`.
- Toda tabla con datos de empresa incluye `empresa_id bigint not null` con clave foránea a `empresa`. Las claves foráneas entre tablas de empresa son compuestas (`empresa_id`, `id`) para impedir referencias entre empresas.
- Los montos se guardan con precisión de dos decimales (`numeric(12,2)`); los campos de ingresos cifrados guardan el monto en texto decimal dentro del valor cifrado (ver 3.4 y N-01).
- Los atributos marcados con "PENDIENTE" dependen de una pregunta abierta y no se implementan hasta resolverla.

### 3.2 Entidades principales

#### `empresa`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `id` | bigint | Clave primaria. |
| `razon_social` | varchar(200) | Obligatorio. |
| `ruc` | char(11) | Obligatorio, único, 11 dígitos. Atributo propuesto. |
| `plazo_retencion_anios` | smallint | Obligatorio, `check (plazo_retencion_anios >= 5)` (RN-005). |

#### `usuario`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. Usuarios que atienden varias empresas: PENDIENTE (PREG-06). |
| `nombre_usuario` | varchar(60) | Único por empresa. Mecanismo de ingreso: PENDIENTE (PREG-07). |
| `credencial_hash` | bytea | Resultado de un algoritmo de derivación de claves, nunca la credencial. Algoritmo: ver ADR-0005. |
| `empleado_id` | bigint | Opcional; vínculo con el legajo. Modelo de roles: PENDIENTE (PREG-04). |
| `intentos_fallidos` | smallint | Obligatorio, por defecto 0. |
| `bloqueado_hasta` | timestamptz | Nulo si no está bloqueado (RN-004). |
| `activo` | boolean | Obligatorio. |

#### `usuario_rol`
Tabla puente `usuario` ↔ rol. Roles permitidos: `administrador_rrhh`, `contador`, `jefe_directo`, `empleado`. Mientras PREG-04 siga abierta se impone una restricción única por usuario que aplica RN-001 (exactamente un rol); si se decide permitir varios roles, se retira esa restricción sin cambiar el modelo.

#### `regimen_laboral`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `codigo` | varchar(30) | Único. Ejemplos: `regimen_general`, `mype`. |
| `nombre` | varchar(100) | Obligatorio. |
| `reglas_certificadas` | boolean | Obligatorio, por defecto `false`. El bloqueo del cálculo para regímenes sin certificar es PENDIENTE (PREG-02). |

Es una tabla global del sistema, sin `empresa_id`, porque describe regímenes legales y no datos de una empresa.

#### `empleado`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. |
| `tipo_documento` | varchar(20) | Obligatorio. Tipos admitidos distintos de `DNI`: PENDIENTE (PREG-14). |
| `numero_documento` | bytea | Cifrado AES-256. Con tipo `DNI`, 8 dígitos numéricos validados antes de cifrar (RN-006, RN-007). |
| `numero_documento_indice` | bytea | Valor derivado para búsqueda y unicidad. PENDIENTE (PREG-14, PREG-13). |
| `nombre_completo` | bytea | Cifrado AES-256. |
| `telefono` | bytea | Cifrado AES-256. |
| `direccion` | bytea | Cifrado AES-256. |
| `fecha_ingreso` | date | Obligatorio. |
| `regimen_id` | bigint | Obligatorio; exactamente un régimen (RN-008). |
| `remuneracion_mensual` | bytea | Cifrado AES-256; monto mayor a `0.00` validado antes de cifrar (RN-009). |
| `activo` | boolean | Obligatorio. |

#### `planilla`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. |
| `periodo` | char(7) | Formato `MM/AAAA`, por ejemplo `10/2026`. Único por empresa; ajustes y rectificaciones: PENDIENTE (PREG-09). |
| `estado` | varchar(10) | `abierta` o `cerrada`. Una planilla `cerrada` no se modifica (RN-014). |
| `cerrada_en` | timestamptz | Nulo mientras esté abierta. |
| `cerrada_por` | bigint | Usuario que confirmó el cierre (RN-012). |

#### `planilla_detalle`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. |
| `planilla_id` | bigint | Obligatorio. |
| `empleado_id` | bigint | Obligatorio; único por planilla. |
| `remuneracion_bruta` | bytea | Cifrado AES-256. |
| `total_descuentos` | bytea | Cifrado AES-256. Desglose por concepto: PENDIENTE (PREG-01). |
| `remuneracion_neta` | bytea | Cifrado AES-256; bruta menos descuentos (RN-011). Un neto menor a `0.00` detiene el cálculo y genera una alerta (RN-013). |

#### `boleta`
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. |
| `planilla_detalle_id` | bigint | Obligatorio, único: una boleta por empleado y planilla (RN-015). |
| `generada_en` | timestamptz | Obligatorio. Contenido mínimo de la boleta: PENDIENTE (PREG-18). |

#### `auditoria_decisiones` (solo inserción)
| Atributo | Tipo | Restricciones y notas |
| :--- | :--- | :--- |
| `empresa_id` | bigint | Obligatorio. |
| `usuario_id` | bigint | Obligatorio (RN-024). |
| `timestamp` | timestamptz | Obligatorio (RN-024). El nombre sigue la constitución; podría cambiar según PREG-20. |
| `justificacion` | text | Obligatoria, no vacía (RN-024). |
| `tipo_decision` | varchar(40) | Por ejemplo `cierre_planilla`, `aprobacion_exportacion`, `decision_vacaciones`. Lista cerrada: PENDIENTE (PREG-08). |
| `recurso_tipo`, `recurso_id` | varchar(40), bigint | Recurso sobre el que se decide. |
| `resultado` | varchar(20) | Por ejemplo `aprobada`, `rechazada`, `confirmada`. |

#### `auditoria_accesos` (solo inserción)
Atributos: `empresa_id`, `usuario_id`, `recurso_tipo`, `recurso_id`, `leido_en timestamptz` (RN-020). Lista de recursos sensibles auditados: ver 3.4.

### 3.3 Otras entidades

| Entidad | Atributos clave | HUs | Estado |
| :--- | :--- | :--- | :--- |
| `alerta_operativa` | `empresa_id`, `tipo`, `recurso_tipo`, `recurso_id`, `estado` | HU-012 | Destinatario: PENDIENTE (H-007) |
| `archivo_sunat` | `empresa_id`, `tipo` (`t_registro` o `plame`), `periodo`, `version_layout`, `estado` (`pendiente_aprobacion`, `aprobada`), `solicitado_por`, `aprobado_por`, `decision_id` | HU-016, HU-017 | Layout y bajas: PENDIENTE (PREG-10) |
| `definicion_layout_sunat` | `tipo`, `version`, `vigente_desde`, `vigente_hasta`, `definicion` (jsonb) | HU-016 | PENDIENTE (PREG-10) |
| `solicitud_vacaciones` | `empresa_id`, `empleado_id`, `dias` (entero mayor a 0), `estado` (`pendiente`, `aprobada`, `rechazada`), `alerta` | HU-020, HU-021, HU-022 | Fechas, cancelación y saldo negativo: PENDIENTE (PREG-12) |
| `vacaciones_periodo` | `empresa_id`, `empleado_id`, `dias_ganados`, `dias_gozados` | HU-019, HU-026 | PENDIENTE (PREG-12) |
| `calculo_beneficio` | `empresa_id`, `tipo` (`gratificacion_julio`, `cts_noviembre`), `anio`, `estado` (`calculado`, `aprobado`), `aprobado_por` | HU-023, HU-024, HU-025 | PENDIENTE (PREG-11) |
| `inasistencia` | `empresa_id`, `empleado_id`, `fecha`, `estado` (`registrada`, `injustificada`) | HU-028 | PENDIENTE (PREG-17) |
| `importacion_empleados` | `empresa_id`, `usuario_id`, `nombre_archivo`, `filas`, `estado` (`vista_previa`, `confirmada`, `descartada`) | HU-027 | PENDIENTE (PREG-15) |

### 3.4 Relaciones

| Relación | Cardinalidad |
| :--- | :--- |
| `empresa` — `usuario` | 1:N (N:M si PREG-06 permite que un usuario atienda varias empresas) |
| `usuario` — rol | N:M mediante `usuario_rol` (1:1 mientras rija RN-001) |
| `usuario` — `empleado` | 1:1 opcional |
| `empresa` — `empleado`, `planilla`, `archivo_sunat`, `calculo_beneficio` | 1:N |
| `regimen_laboral` — `empleado` | 1:N |
| `planilla` — `planilla_detalle` | 1:N |
| `empleado` — `planilla_detalle` | 1:N |
| `planilla_detalle` — `boleta` | 1:1 |
| `empleado` — `solicitud_vacaciones`, `vacaciones_periodo`, `inasistencia` | 1:N |
| `auditoria_decisiones` — recurso decidido | N:1 polimórfica por `recurso_tipo` y `recurso_id` |

### 3.5 Notas de seguridad

| Campo | Tratamiento | Principio |
| :--- | :--- | :--- |
| `numero_documento`, `nombre_completo`, `telefono`, `direccion` | Cifrado AES-256 en reposo | PRINCIPIO-004 |
| `remuneracion_mensual`, `remuneracion_bruta`, `total_descuentos`, `remuneracion_neta` (ingresos) | Cifrado AES-256 en reposo | PRINCIPIO-004 |
| `credencial_hash` | Se guarda un derivado irreversible de la credencial | PRINCIPIO-004 |
| Certificados médicos, discapacidad y datos biométricos | Cifrado AES-256, acceso por rol y registro de cada lectura. No se construyen en esta versión (C-01 y biometría fuera de alcance), pero el modelo debe poder incorporarlos | PRINCIPIO-004 |

- **Tránsito:** TLS 1.3 entre navegador y VPS y también en la conexión de la API con PostgreSQL.
- **Respaldos:** cifrados con AES-256 y con la misma retención que fije cada empresa, con un mínimo de 5 años (RN-005).
- **Auditoría:** `auditoria_accesos` registra la lectura de certificados médicos (RN-020) y, de forma propuesta, la lectura de cualquier campo cifrado de un empleado (lista de recursos auditados: PENDIENTE de PREG-04). Ambas tablas de auditoría son de solo inserción (ADR-0006).
- **Logs de aplicación:** nunca incluyen documento, teléfono ni otros datos personales (RN-021).
- **Aislamiento:** además del filtro por `empresa_id` en la aplicación, se propone activar seguridad a nivel de fila de PostgreSQL como segunda barrera (ADR-0003).

---

## 4. API Contracts

### 4.1 Convenciones comunes
- **Base:** `/api/v1`. Contratos compatibles con OpenAPI 3 en `docs/openapi/rh-api.yaml` (PRINCIPIO-012).
- **Formato:** JSON con codificación UTF-8. Las rutas y los campos están en español.
- **Autenticación:** `Authorization: Bearer <token>`. El token firmado lleva `sub` (usuario), `empresa_id`, `roles` y `exp`. La empresa se toma siempre del token; si una petición envía otro `empresa_id`, se ignora.
- **Montos:** texto decimal con dos decimales (`"2500.00"`); la PWA los muestra como `S/ 2,500.00`.
- **Fechas:** `DD/MM/AAAA`; períodos de planilla `MM/AAAA`; instantes en ISO 8601 con desfase `-05:00` (formato en la API: PROPUESTA, ver N-02).
- **Errores:** cuerpo `{"codigo": "RN-006", "mensaje": "El DNI debe tener 8 dígitos numéricos", "detalles": []}`.
- **Códigos comunes:** `400` petición mal formada, `401` sin token válido, `403` rol no autorizado, `404` recurso inexistente o de otra empresa, `429` demasiadas peticiones, `500` error interno sin detalles personales.
- **Límite de peticiones:** valor por definir con el equipo (propuesta de diseño); se implementa sin librerías externas hasta que un ADR lo apruebe.
- **Estados:** **LISTA** (se puede implementar), **PENDIENTE** (el contrato es una propuesta bloqueada por una PREG).

### 4.2 Resumen de endpoints

| ID | Método y ruta | HU | RN | Estado |
| :--- | :--- | :--- | :--- | :--- |
| E-01 | `POST /api/v1/autenticacion/ingresar` | HU-002 | RN-004 | PENDIENTE (PREG-07) |
| E-02 | `POST /api/v1/usuarios` | HU-001 | RN-001, RN-002 | PENDIENTE (PREG-04) |
| E-03 | `POST /api/v1/empleados` | HU-005, HU-006, HU-007, HU-008 | RN-006, RN-007, RN-008, RN-009 | LISTA (HU-005, HU-008); PENDIENTE (HU-006, HU-007) |
| E-04 | `GET /api/v1/empleados/{id}` | HU-003 | RN-002, RN-003 | LISTA |
| E-05 | `DELETE /api/v1/empleados/{id}` | HU-009 | RN-010, RN-005 | PENDIENTE (PREG-03) |
| E-06 | `POST /api/v1/planillas` | HU-010, HU-012 | RN-011, RN-013 | PENDIENTE (PREG-01) |
| E-07 | `POST /api/v1/planillas/{id}/cierre` | HU-011, HU-013 | RN-012, RN-014, RN-024 | LISTA |
| E-08 | `GET /api/v1/boletas/{id}` | HU-015 | RN-016, RN-003 | LISTA |
| E-09 | `POST /api/v1/archivos-sunat/exportaciones` | HU-016, HU-018 | RN-017, RN-019 | PENDIENTE (PREG-10); validación de HU-018 LISTA |
| E-10 | `POST /api/v1/archivos-sunat/exportaciones/{id}/aprobacion` | HU-017 | RN-018, RN-024 | PENDIENTE (PREG-08, PREG-10) |
| E-11 | `POST /api/v1/solicitudes-vacaciones` | HU-020 | RN-027 | PENDIENTE (PREG-05, PREG-12) |
| E-12 | `POST /api/v1/solicitudes-vacaciones/{id}/decision` | HU-021, HU-022 | RN-028, RN-025, RN-024 | PENDIENTE (PREG-05, PREG-12); HU-022 LISTA |

### 4.3 Contratos

#### E-01 `POST /api/v1/autenticacion/ingresar`
Ingreso de un usuario. **Autenticación:** no. **Límite de peticiones:** sí, por origen (valor por definir). El bloqueo tras 3 intentos fallidos durante 15 minutos es una propuesta de diseño (RN-004).

Solicitud:
```json
{ "nombre_usuario": "aquispe", "credencial": "********" }
```
Respuesta `200`:
```json
{
  "token": "<token firmado>",
  "tipo": "Bearer",
  "expira_en": "2026-11-08T10:15:00-05:00",
  "usuario": { "id": 17, "nombre_completo": "Ana Quispe", "empresa_id": 1, "roles": ["administrador_rrhh"] }
}
```
| Código | Significado |
| :--- | :--- |
| 200 | Ingreso correcto. |
| 400 | Faltan campos. |
| 401 | Credenciales incorrectas; suma un intento fallido. |
| 423 | Cuenta bloqueada; el cuerpo incluye `bloqueado_hasta`. |
| 429 | Demasiadas peticiones. |

#### E-02 `POST /api/v1/usuarios`
Crea un usuario en la empresa del token con exactamente un rol (RN-001). **Autenticación:** sí. **Roles:** `administrador_rrhh`. **Límite de peticiones:** general.

Solicitud:
```json
{ "nombre_usuario": "lmendoza", "nombre_completo": "Luis Mendoza", "rol": "empleado", "empleado_id": 42 }
```
Respuesta `201`:
```json
{ "id": 18, "nombre_usuario": "lmendoza", "nombre_completo": "Luis Mendoza", "empresa_id": 1, "roles": ["empleado"] }
```
| Código | Significado |
| :--- | :--- |
| 201 | Usuario creado. |
| 400 | Petición mal formada. |
| 401 | Sin token válido. |
| 403 | El rol no puede crear usuarios. |
| 409 | `nombre_usuario` ya existe en la empresa. |
| 422 | Rol ausente, inválido o más de uno (RN-001). |

#### E-03 `POST /api/v1/empleados`
Registra un empleado; cifra los campos protegidos antes de guardar. **Autenticación:** sí. **Roles:** `administrador_rrhh`. **Límite de peticiones:** general.

Solicitud:
```json
{
  "tipo_documento": "DNI",
  "numero_documento": "71234567",
  "nombre_completo": "Luis Mendoza",
  "telefono": "987654321",
  "direccion": "Av. Ejemplo 123, Lima",
  "fecha_ingreso": "15/02/2026",
  "regimen_id": 1,
  "remuneracion_mensual": "2500.00"
}
```
Respuesta `201`:
```json
{
  "id": 42,
  "tipo_documento": "DNI",
  "nombre_completo": "Luis Mendoza",
  "fecha_ingreso": "15/02/2026",
  "regimen": { "id": 1, "nombre": "Régimen General" },
  "remuneracion_mensual": "2500.00"
}
```
| Código | Significado |
| :--- | :--- |
| 201 | Empleado creado. |
| 400 | Petición mal formada. |
| 401 | Sin token válido. |
| 403 | Rol no autorizado. |
| 409 | Empleado ya registrado en la empresa (PENDIENTE, PREG-14). |
| 422 | Regla violada: documento (RN-006), régimen ausente (RN-008) o remuneración menor o igual a `0.00` (RN-009); el campo `codigo` indica la regla. |

La respuesta no devuelve el documento, el teléfono ni la dirección; se leen con E-04 y quedan auditados.

#### E-04 `GET /api/v1/empleados/{id}`
Devuelve un empleado de la empresa del token. **Autenticación:** sí. **Roles:** `administrador_rrhh` (permisos de otros roles: PENDIENTE, PREG-04). **Límite de peticiones:** general. Registra la lectura en `auditoria_accesos`.

Respuesta `200`:
```json
{
  "id": 42,
  "tipo_documento": "DNI",
  "numero_documento": "71234567",
  "nombre_completo": "Luis Mendoza",
  "telefono": "987654321",
  "fecha_ingreso": "15/02/2026",
  "regimen": { "id": 1, "nombre": "Régimen General" },
  "remuneracion_mensual": "2500.00"
}
```
| Código | Significado |
| :--- | :--- |
| 200 | Empleado encontrado. |
| 401 | Sin token válido. |
| 403 | Rol no autorizado. |
| 404 | No existe o pertenece a otra empresa (RN-003). |

#### E-05 `DELETE /api/v1/empleados/{id}` (PENDIENTE, PREG-03)
Elimina un legajo solo con confirmación explícita (RN-010). La semántica (borrado físico, archivado o eliminación tras vencer la retención de RN-005) depende de PREG-03. **Autenticación:** sí. **Roles:** `administrador_rrhh`.

Solicitud (propuesta):
```json
{ "confirmado": true, "justificacion": "Legajo duplicado" }
```
| Código | Significado |
| :--- | :--- |
| 204 | Eliminación o archivado confirmado y auditado. |
| 401 / 403 / 404 | Sin token, rol no autorizado, inexistente o de otra empresa. |
| 409 | El plazo de retención aún no permite la eliminación. |
| 428 | Falta la confirmación humana. |

#### E-06 `POST /api/v1/planillas` (PENDIENTE, PREG-01)
Calcula la planilla de un período. Los conceptos del cálculo no están definidos; el contrato fija solo el resultado por empleado. **Autenticación:** sí. **Roles:** `administrador_rrhh`.

Solicitud:
```json
{ "periodo": "10/2026" }
```
Respuesta `201` (valores ilustrativos de RN-011, ⚠️ sujetos a validación por contador o abogado laboral):
```json
{
  "id": 9,
  "periodo": "10/2026",
  "estado": "abierta",
  "detalle": [
    { "empleado_id": 42, "remuneracion_bruta": "2500.00", "total_descuentos": "325.00", "remuneracion_neta": "2175.00" }
  ],
  "alertas": []
}
```
| Código | Significado |
| :--- | :--- |
| 201 | Planilla calculada. |
| 401 / 403 | Sin token o rol no autorizado. |
| 409 | Ya existe una planilla para el período. |
| 422 | Cálculo detenido por un neto menor a `0.00` (RN-013); el cuerpo incluye la alerta y el `empleado_id`. También se usa si el régimen no tiene reglas certificadas (PREG-02). |

#### E-07 `POST /api/v1/planillas/{id}/cierre`
Cierra una planilla tras la confirmación explícita de un humano; registra la decisión y deja la planilla en solo lectura (RN-012, RN-014, RN-024). **Autenticación:** sí. **Roles:** `administrador_rrhh`. **Límite de peticiones:** general.

Solicitud:
```json
{ "justificacion": "Planilla revisada y conforme" }
```
Respuesta `200`:
```json
{
  "id": 9,
  "periodo": "10/2026",
  "estado": "cerrada",
  "cerrada_en": "2026-10-30T17:45:00-05:00",
  "decision_id": 301
}
```
| Código | Significado |
| :--- | :--- |
| 200 | Planilla cerrada y decisión registrada. |
| 401 | Sin token válido. |
| 403 | El rol no puede cerrar planillas (RN-012). |
| 404 | No existe o es de otra empresa. |
| 409 | Ya está cerrada o tiene un cálculo detenido. |
| 422 | Justificación vacía. |

La generación de boletas (HU-014) se dispara al cierre; su contenido es PENDIENTE (PREG-18). Ningún proceso programado ni agente de IA puede invocar este endpoint (RN-012).

#### E-08 `GET /api/v1/boletas/{id}`
Devuelve una boleta. **Autenticación:** sí. **Roles:** `empleado` (solo la propia) y `administrador_rrhh`. **Límite de peticiones:** general. Registra la lectura en `auditoria_accesos`.

Respuesta `200` (contenido mínimo PENDIENTE, PREG-18):
```json
{
  "id": 88,
  "empleado_id": 42,
  "periodo": "10/2026",
  "remuneracion_bruta": "2500.00",
  "total_descuentos": "325.00",
  "remuneracion_neta": "2175.00",
  "generada_en": "2026-10-30T17:45:00-05:00"
}
```
| Código | Significado |
| :--- | :--- |
| 200 | Boleta propia o permitida. |
| 401 | Sin token válido. |
| 403 | Un empleado solicita la boleta de otro empleado de su empresa (RN-016). |
| 404 | No existe o pertenece a otra empresa (RN-003). |

#### E-09 `POST /api/v1/archivos-sunat/exportaciones` (PENDIENTE, PREG-10)
Solicita la exportación de un archivo plano. Valida que todos los trabajadores tengan documento válido (RN-019) y deja la solicitud pendiente de aprobación. **Autenticación:** sí. **Roles:** `administrador_rrhh`, `contador`.

Solicitud:
```json
{ "tipo": "plame", "periodo": "10/2026" }
```
Respuesta `202`:
```json
{ "id": 5, "tipo": "plame", "periodo": "10/2026", "version_layout": "<versión vigente>", "estado": "pendiente_aprobacion" }
```
| Código | Significado |
| :--- | :--- |
| 202 | Solicitud registrada, pendiente de aprobación. |
| 401 / 403 | Sin token o rol no autorizado. |
| 404 | La planilla no existe o es de otra empresa. |
| 409 | La planilla no está cerrada o ya hay una exportación pendiente. |
| 422 | Trabajadores sin documento válido (RN-019); el cuerpo lista `trabajadores_afectados` con sus nombres. |

#### E-10 `POST /api/v1/archivos-sunat/exportaciones/{id}/aprobacion` (PENDIENTE, PREG-08 y PREG-10)
Aprueba la exportación y habilita la descarga del archivo (`GET .../{id}/descarga`, tipo `text/plain`). **Autenticación:** sí. **Roles:** `administrador_rrhh`. Si el solicitante puede aprobar su propia solicitud está pendiente (PREG-08).

Solicitud:
```json
{ "justificacion": "Datos revisados contra la planilla cerrada" }
```
Respuesta `200`:
```json
{ "id": 5, "estado": "aprobada", "decision_id": 302, "descarga": "/api/v1/archivos-sunat/exportaciones/5/descarga" }
```
| Código | Significado |
| :--- | :--- |
| 200 | Exportación aprobada y decisión registrada. |
| 401 / 403 | Sin token o rol no autorizado. |
| 404 | No existe o es de otra empresa. |
| 409 | La exportación no está pendiente de aprobación. |

#### E-11 `POST /api/v1/solicitudes-vacaciones` (PENDIENTE, PREG-05 y PREG-12)
Registra una solicitud de vacaciones. Si excede el saldo, la deriva a RRHH con una alerta y no la rechaza (RN-027). **Autenticación:** sí. **Roles:** `empleado`.

Solicitud:
```json
{ "empleado_id": 42, "dias": 25 }
```
Respuesta `201`:
```json
{ "id": 12, "empleado_id": 42, "dias": 25, "estado": "pendiente", "alerta": "excede saldo" }
```
| Código | Significado |
| :--- | :--- |
| 201 | Solicitud registrada como `pendiente`, con alerta si excede el saldo. |
| 400 | Petición mal formada. |
| 401 / 403 | Sin token o rol no autorizado. |
| 404 | El empleado no existe o es de otra empresa. |

#### E-12 `POST /api/v1/solicitudes-vacaciones/{id}/decision` (PENDIENTE, PREG-05 y PREG-12)
Registra la decisión humana sobre una solicitud y, si se aprueba, descuenta el saldo (RN-028). Rechaza cualquier invocación de un agente de IA (RN-025). **Autenticación:** sí. **Roles:** `administrador_rrhh` (el aprobador definitivo depende de PREG-05).

Solicitud:
```json
{ "resultado": "aprobada", "justificacion": "Sin superposición con el cierre contable" }
```
Respuesta `200`:
```json
{ "id": 12, "estado": "aprobada", "saldo_dias": 12, "decision_id": 303 }
```
| Código | Significado |
| :--- | :--- |
| 200 | Decisión registrada. |
| 401 | Sin token válido. |
| 403 | Rol no autorizado o petición originada por un agente de IA (RN-025). |
| 404 | No existe o es de otra empresa. |
| 409 | La solicitud ya fue decidida. |
| 422 | Justificación vacía. |

Las propuestas de un agente de IA se guardan como sugerencias de lectura y no cambian el estado de la solicitud (HU-022).

---

## 5. Decisiones técnicas (ADRs)

### ADR-0001: Stack tecnológico base
- **Fecha:** 08/11/2026 (registra lo establecido en la constitución)
- **Estado:** APROBADA (PRINCIPIO-002)
- **Contexto:** El proyecto necesita un stack único que los agentes de desarrollo no puedan alterar.
- **Decisión:** React 18+ como PWA, Node.js 20+ con Express y PostgreSQL 16+.
- **Alternativas consideradas:** otros frameworks de backend, bases de datos NoSQL y aplicaciones móviles nativas; todas prohibidas sin ADR aprobado.
- **Consecuencias:** (+) alcance de librerías conocido y homogeneidad. (−) toda necesidad fuera del stack, como JWT, hash de credenciales, lectura de Excel o generación de PDF, requiere su propio ADR.

### ADR-0002: Monolito modular en lugar de microservicios
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA
- **Contexto:** Empresas pequeñas, equipo reducido y un solo VPS; el sistema tiene módulos con límites claros pero comparten transacciones, como cerrar la planilla, generar boletas y auditar.
- **Decisión:** Un único proceso Express con módulos internos (C-02 a C-07), comunicados por llamadas en proceso, y una única base de datos.
- **Alternativas consideradas:** microservicios por dominio (más despliegues, redes internas y secretos que cifrar); un monolito sin módulos (más rápido al inicio, difícil de mantener).
- **Consecuencias:** (+) transacciones simples entre planilla, boletas y auditoría, menos operación y menor costo. (−) un fallo afecta a todo el sistema; los módulos deben vigilarse para no acoplarse.

### ADR-0003: Aislamiento multiempresa por columna `empresa_id` con seguridad a nivel de fila
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-06)
- **Contexto:** PRINCIPIO-011 exige que ninguna consulta cruce datos entre empresas. PREG-06 define si un usuario puede atender varias empresas.
- **Decisión:** Una base de datos compartida; `empresa_id` en cada tabla; claves foráneas compuestas; filtro obligatorio por `empresa_id` del token en cada consulta; y como segunda barrera, políticas de seguridad a nivel de fila de PostgreSQL (función nativa, sin librerías nuevas).
- **Alternativas consideradas:** esquema por empresa; base de datos por empresa (mayor aislamiento, más costo y operación).
- **Consecuencias:** (+) simple, barato y verificable con un test de integración (RN-002, RN-003). (−) un error en una consulta podría exponer datos si falla también la segunda barrera; si PREG-06 permite varias empresas por usuario, el token deberá emitirse por empresa activa.

### ADR-0004: Cifrado AES-256 en la capa de aplicación y custodia de claves fuera de la base
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-13 y PREG-14)
- **Contexto:** PRINCIPIO-004 exige cifrar datos personales e ingresos con AES-256. Los administradores de la base de datos y los respaldos no deben ver valores en claro.
- **Decisión propuesta:** AES-256 en modo autenticado mediante el módulo `crypto` de Node.js, con la clave fuera de la base de datos; se guarda `bytea` (valor aleatorio de inicio, texto cifrado y etiqueta de autenticación). Búsqueda y unicidad mediante un valor derivado separado (PREG-14). El modelo de claves (única, por empresa o servicio propio) lo decide PREG-13.
- **Alternativas consideradas:** extensión de cifrado de PostgreSQL (la clave pasa por la base de datos y queda en logs); servicio de gestión de claves en la nube (transferencia fuera del Perú, PRINCIPIO-003); librería de cifrado de terceros (REQUIERE ADR APROBADO).
- **Consecuencias:** (+) la base solo contiene valores cifrados; sin dependencias nuevas. (−) no se pueden hacer consultas SQL sobre campos cifrados; la rotación de claves exige reprocesar datos y debe definirse.

### ADR-0005: Autenticación con token firmado y claims de empresa y roles
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-07, PREG-04 y PREG-06)
- **Contexto:** La constitución toma `empresa_id` del JWT. No están definidos el mecanismo de ingreso, la expiración de sesión ni el modelo de roles.
- **Decisión propuesta:** Token firmado con `sub`, `empresa_id`, `roles` y `exp`, validado en C-02 en cada petición; derivación de claves de credenciales con el módulo `crypto` de Node.js; bloqueo por intentos fallidos guardado en `usuario` (RN-004). Duración del token, segundo factor y recuperación de acceso quedan para PREG-07.
- **Alternativas consideradas:** sesiones del lado del servidor con cookie, guardadas en PostgreSQL (revocación inmediata, más estado); librerías de JWT o de hash de contraseñas (REQUIEREN ADR APROBADO).
- **Consecuencias:** (+) sin estado en el servidor y aislamiento por empresa en cada petición. (−) la revocación inmediata de un token es más compleja; la firma y verificación manuales exigen pruebas rigurosas.

### ADR-0006: Confirmación humana como flujo de dos pasos y auditoría de solo inserción
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-08)
- **Contexto:** PRINCIPIO-006 prohíbe decisiones automáticas sobre derechos del trabajador y PRINCIPIO-008 exige confirmación para acciones destructivas o masivas. RN-024 exige registrar usuario, fecha y justificación.
- **Decisión propuesta:** Las operaciones sensibles se exponen como endpoints de decisión que requieren rol humano y justificación, y registran la decisión en `auditoria_decisiones` en la misma transacción que el cambio de estado. Los tokens de agentes de IA no tienen permiso de decisión. Las tablas de auditoría solo admiten inserciones: el usuario de base de datos de la aplicación no tiene permisos de actualización ni borrado sobre ellas.
- **Alternativas consideradas:** controles solo en la interfaz (eludibles); disparadores en la base de datos que impidan modificar auditorías (se podrían sumar como defensa adicional).
- **Consecuencias:** (+) la regla se cumple aunque se invoque la API directamente; trazabilidad completa. (−) más endpoints y tablas; la lista cerrada de decisiones sensibles debe definirla el equipo (PREG-08).

### ADR-0007: Montos como texto decimal, aritmética sin coma flotante y formato de fechas
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-01 y de N-01 y N-02)
- **Contexto:** PRINCIPIO-010 exige `numeric(12,2)` y el formato peruano; PRINCIPIO-004 exige cifrar los ingresos, lo que impide guardarlos en una columna numérica.
- **Decisión propuesta:** En el servidor, los montos se calculan en céntimos con enteros de precisión arbitraria del lenguaje y se serializan como texto con dos decimales; los ingresos cifrados guardan ese texto dentro del valor cifrado; las fechas de la API usan `DD/MM/AAAA` y los instantes ISO 8601 con desfase `-05:00`. La regla de redondeo está pendiente de PREG-01.
- **Alternativas consideradas:** `numeric(12,2)` sin cifrar para los ingresos (incumple PRINCIPIO-004); número de coma flotante (errores de precisión); ISO 8601 en todo (incumple una lectura literal de PRINCIPIO-010).
- **Consecuencias:** (+) cálculos exactos y verificables contra los casos certificados. (−) no se pueden sumar montos con SQL; los totales por empresa se calculan en la aplicación.

### ADR-0008: Layouts de archivos SUNAT versionados como datos
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA (depende de PREG-10)
- **Contexto:** SUNAT puede cambiar los formatos de T-Registro y PLAME; RN-017 exige usar el layout vigente. Hoy no existe una fuente de verdad verificable (H-002).
- **Decisión propuesta:** Guardar cada layout como un registro versionado (`definicion_layout_sunat` con `vigente_desde` y `vigente_hasta`) mantenido por el equipo humano; el generador elige la versión según la fecha y registra `version_layout` en `archivo_sunat`. El archivo se arma en memoria y se entrega sin persistirlo en disco.
- **Alternativas consideradas:** layout fijo en el código (cada cambio exige un despliegue); archivos de definición en el repositorio (versionados, pero sin vigencia por fecha).
- **Consecuencias:** (+) el test comprueba el resultado contra una versión concreta; no hay archivos con datos personales en disco. (−) alguien debe actualizar el layout y certificarlo con un contador.

### ADR-0009: Despliegue en VPS de Lima con TLS 1.3 y respaldos cifrados
- **Fecha:** 08/11/2026
- **Estado:** PROPUESTA
- **Contexto:** PRINCIPIO-003 exige un servidor VPS en un datacenter de Lima, sin transferencia internacional de datos.
- **Decisión propuesta:** Un VPS con proveedor local por definir; TLS 1.3 terminado en el propio proceso de Node.js o en un proxy inverso (REQUIERE ADR APROBADO si se usa uno); base de datos accesible solo por red privada o `localhost`; respaldos cifrados con AES-256 en almacenamiento también ubicado en el Perú.
- **Alternativas consideradas:** proveedor de nube con región fuera del Perú (prohibido por PRINCIPIO-003); servicios administrados de base de datos fuera del país (misma prohibición).
- **Consecuencias:** (+) cumple la residencia de datos y limita la superficie de ataque. (−) el equipo asume parches, monitoreo y recuperación; un solo VPS es un punto único de falla hasta que se defina la redundancia.

---

## 6. Restricciones técnicas y dependencias externas

### 6.1 Restricciones alineadas con la constitución

| Restricción | Principio |
| :--- | :--- |
| React 18+ como PWA, Node.js 20+ con Express, PostgreSQL 16+; cambios solo con ADR aprobado. | PRINCIPIO-002 |
| Ley N.° 29733 y D.S. 016-2024-JUS; Oficial de Datos Personales designado y registrado; retención mínima de 5 años. | PRINCIPIO-003 |
| AES-256 en reposo, TLS 1.3 en tránsito, acceso por rol y auditoría de lecturas sensibles. | PRINCIPIO-004 |
| WCAG 2.1 AA y contraste de texto de al menos 4.5:1. | PRINCIPIO-005 |
| Confirmación humana en decisiones sobre derechos del trabajador. | PRINCIPIO-006 |
| Ningún dato de empleados a servicios de terceros sin contrato de encargado y anonimización verificable. | PRINCIPIO-007 |
| Sin eliminaciones de datos críticos, exportaciones masivas ni cambios de stack sin aprobación humana. | PRINCIPIO-008 |
| Cobertura de 80 % en reglas de negocio y 60 % general, y casos de planilla certificados. | PRINCIPIO-009 |
| Soles, `DD/MM/AAAA`, `America/Lima`, punto decimal y coma de miles. | PRINCIPIO-010 |
| Aislamiento de datos entre empresas. | PRINCIPIO-011 |
| Documentación en Markdown, ADRs y OpenAPI. | PRINCIPIO-012 |

### 6.2 Dependencias externas

| Dependencia | Uso | Observaciones |
| :--- | :--- | :--- |
| Formatos de archivo plano de SUNAT (T-Registro y PLAME) | Generación de los archivos | Pueden cambiar; deben mantenerse versionados (ADR-0008). |
| VPS en un datacenter de Lima | Alojamiento de todos los componentes | Proveedor por definir (ADR-0009). |
| Contador colegiado o abogado laboral | Certificación de casos de prueba de planilla y beneficios | Necesario antes de cada despliegue (PRINCIPIO-009). |
| Oficial de Datos Personales y contrato de encargado de tratamiento | Operar con datos reales | Control pendiente (PREG-16). |
| Navegadores modernos con soporte de PWA | Uso por parte del personal y de los empleados | Dispositivos de empleados por validar con el contacto del piloto. |

No hay dependencias de WhatsApp, Yape ni otros servicios de terceros en esta versión.

### 6.3 Consideraciones de infraestructura para el contexto peruano
- **Residencia de datos:** todo el procesamiento y los respaldos permanecen en el Perú.
- **Empresas pequeñas:** el despliegue debe poder operarse con poco personal técnico; por eso se propone un monolito y un solo VPS.
- **Empleados con celular:** la PWA debe ser ligera y usable en la pantalla de un celular; la compatibilidad mínima de dispositivos queda por definir con el contacto del piloto.
- **Modo offline:** queda **fuera de esta versión**. El Spec Pack de RH no lo requiere: la planilla y las aprobaciones necesitan datos consistentes en el servidor.
- **Cambios normativos:** el diseño separa los layouts de SUNAT y las reglas por régimen para actualizarlos sin reescribir módulos.
- **Entornos de prueba:** solo con datos ficticios (PRINCIPIO-007).
- **Librerías y servicios que requieren ADR aprobado antes de usarse:** JWT, hash de credenciales, lectura y escritura de Excel, generación de PDF y proxy inverso.

### 6.4 Decisiones de arquitectura bloqueadas por preguntas abiertas

| ADR | Pregunta abierta | Qué falta decidir |
| :--- | :--- | :--- |
| ADR-0003 | PREG-06 | Si un usuario puede atender varias empresas y quién opera la plataforma. |
| ADR-0004 | PREG-13, PREG-14 | Modelo de claves, rotación y valor derivado para búsquedas. |
| ADR-0005 | PREG-07, PREG-04 | Mecanismo de ingreso, duración de sesión, modelo de roles y matriz de permisos. |
| ADR-0006 | PREG-08 | Lista de decisiones que exigen confirmación y política de doble control. |
| ADR-0007 | PREG-01 | Conceptos de la planilla y regla de redondeo. |
| ADR-0008 | PREG-10 | Fuente del layout vigente, alcance de PLAME y bajas. |
| E-05 y modelo de `empleado` | PREG-03 | Eliminación frente a retención. |
| Cálculos de beneficios y vacaciones | PREG-11, PREG-12 | Reglas de gratificaciones, CTS y vacaciones. |

### 6.5 Cuestiones nuevas detectadas durante el diseño
Estos puntos no figuran en `05-preguntas-abiertas.md` y requieren decisión humana; conviene agregarlos como preguntas abiertas.

| ID | Cuestión | Opciones |
| :--- | :--- | :--- |
| N-01 | PRINCIPIO-004 exige cifrar los ingresos con AES-256 y el ejemplo de PRINCIPIO-010 los guarda como `numeric(12,2)`; ambos no pueden cumplirse a la vez en la misma columna. | (1) Cifrar los ingresos por empleado y calcular en la aplicación; (2) guardar `numeric(12,2)` y tratar solo los datos de identidad como cifrados, con un ADR de excepción; (3) cifrar por empleado y mantener totales agregados sin cifrar. |
| N-02 | PRINCIPIO-010 exige `DD/MM/AAAA` en lo "mostrado o procesado", lo que podría incluir los datos que viajan por la API. | (1) `DD/MM/AAAA` también en la API; (2) ISO 8601 en la API y formato peruano solo en la interfaz, con un ADR que aclare el alcance. |
