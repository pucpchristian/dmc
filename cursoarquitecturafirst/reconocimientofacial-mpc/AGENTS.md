# Módulo Operativo y Control de Asistencia Omnicanal

## Qué es el sistema
Módulo de asistencia para empresas de seguridad y outsourcing en Perú. El Supervisor de Ronda
registra la asistencia del personal con **marcación facial con prueba de vida**, validando la
**geocerca de 50 m** (Haversine) y bloqueando fraudes (ubicación simulada, root/jailbreak). Los
relojes **ZKTeco** envían marcaciones por ADMS. El Administrador ve un **mapa GPS** con un enlace
firmado (sin usuario/contraseña) y el DPO atiende **ARCO** con crypto-shred (Ley N.° 29733).

Usa una API FastAPI, una pantalla Streamlit y SQLite, con Poetry (`package-mode = false`).
La especificación completa está en `docs/requerimientos/` (constitución, reglas RN, HU, arquitectura).

## Comandos
- Instalar dependencias: `poetry install`
- Crear la base con datos sintéticos: `poetry run python scripts/create_db.py` (`--reset` para recrearla; muestra el PIN de demostración una sola vez)
- Levantar la API: `poetry run uvicorn app.main:app --reload`
- Emitir el enlace firmado del dashboard: `poetry run python scripts/issue_token.py`
- Levantar la pantalla: `poetry run streamlit run ui/streamlit_app.py`
- Aplicar retención y crypto-shred vencidos: `poetry run python scripts/apply_retention.py`
- Ejecutar pruebas: `poetry run pytest -q`
- Revisar estilo: `poetry run ruff check .`
- Activar los hooks de Git: `git config core.hooksPath .githooks`
- Ejecutar los hooks en todos los archivos: `poetry run pre-commit run --all-files`

## Arquitectura
- `app/`: API dividida por contextos (ver `docs/arquitectura.md`).
  - `geofence.py` y `biometrics.py`: reglas puras (Haversine + epsilon, liveness, match 1:1, AES-256-GCM).
  - `security.py`: tokens HMAC de 12 h, PIN con PBKDF2, hashes de consentimiento y `worker_hash`.
  - `audit.py`: único punto de escritura del log inmutable.
- `ui/`: pantalla Streamlit; solo habla con la API.
- `db/schema.sql`: esquema SQLite con triggers de solo inserción en `audit_logs`.
- `scripts/`: creación de la base, token del dashboard, retención y configuración MCP.
- `mcp_servers/`, `rag/`: herramientas para agentes de IA.
- `tests/`: pruebas automatizadas con datos sintéticos.
- `docs/adr/`: decisiones de arquitectura; `docs/trazabilidad.md`: RN → código → prueba.

## Reglas
- **Idioma (PRINCIPIO-001):** identificadores de código en inglés; documentación, comentarios, mensajes de la API, UI y nombres descriptivos de pruebas en español neutro.
- **Datos sintéticos (RN-015):** nunca usar fotos, DNI, nombres ni coordenadas reales en pruebas, ejemplos o prompts.
- **Sin secretos en el código (PRINCIPIO-007):** el secreto de tokens se toma de `FACIAL_TOKEN_SECRET` o de `data/.token_secret`; las claves AES viven en la tabla `encryption_keys` (KMS simulado).
- No modificar `db/schema.sql` ni desactivar o alterar pruebas para que pasen; esos cambios requieren revisión humana.
- Toda marcación o rechazo debe registrarse con `app.audit.record_event` / `reject`; `audit_logs` es de solo inserción.
- Ejecutar los scripts y comandos de Python del proyecto mediante `poetry run`.
- Agregar dependencias únicamente con `poetry add` (desarrollo: `poetry add --group dev`).
- Usar SQL parametrizado; nunca interpolar valores en consultas.
- Cada endpoint debe tener al menos una prueba.
- No leer `.env` ni el contenido de `data/` ni de `logs/`.
- Mantener `package-mode = false`.
- No documentar comandos de ejecución que todavía no existan.
- Mantener instalado el hook de pre-commit y corregir los errores de Ruff antes de crear un commit; no omitir el hook.

## Herramientas MCP
- asistencia-archivos: lee archivos del proyecto (solo lectura, sin .env/.git/data/logs) y
  `find_rule("RN-017-A")` devuelve el texto de una regla de negocio. Guarda notas en `docs/notas/`.
- asistencia-db: consultas SELECT (máx. 50 filas, 2 s), esquema en `esquema://asistencia`,
  `geofence_summary`, `fraud_attempts`, y `revoke_consent` vía API (requiere uvicorn).
  Oculta vectores faciales, claves y hashes; enmascara correos y DNI. Todo queda en `logs/auditoria_mcp.jsonl`.
- asistencia-contexto: `search_code(query)` busca por significado en código, docs y requerimientos.
  Úsalo ANTES de modificar algo que no sabes dónde está.
- Probar sin agente: `poetry run python scripts/try_mcp.py mcp_servers/fs_server.py`
- Regenerar configuración: `poetry run python scripts/configure_mcp.py`
- Instalar el grupo RAG (Chroma + Ollama con `nomic-embed-text`): `poetry install --with rag`
- Reindexar tras cambios: `poetry run python rag/index.py`
- Medir la calidad del buscador: `poetry run python rag/evaluate.py`
