# ADR 0003: Log de auditoría inmutable con triggers de SQLite

## Estado
Propuesto.

## Fecha
2026-12-12.

## Contexto
PRINCIPIO-009 y RN-016 exigen que todo intento de marcación (aceptado o rechazado) y toda modificación manual quede en un log de **solo inserción** con 8 campos obligatorios y un enumerado cerrado de `event_type`. RNF-010 pide que no se pueda modificar ni borrar. A la vez, RN-033-D exige que, tras un crypto-shred, el log se conserve solo con `worker_hash`.

## Decisión
- Tabla `audit_logs` con `CHECK` sobre los 22 tipos de evento de la constitución y `device_info` como JSON.
- Trigger `audit_logs_no_delete`: aborta cualquier `DELETE`.
- Trigger `audit_logs_no_update`: aborta cualquier `UPDATE`, **excepto** poner `worker_id` en `NULL` cuando ya existe `worker_hash` y ninguna otra columna cambia (seudonimización de RN-033-D).
- `worker_hash = sha256(worker_id:per_tenant_salt)` se calcula **al insertar**, así la seudonimización posterior no necesita reescribir la fila.
- Un único punto de escritura en código: `app.audit.record_event`. `reject` audita con su propio commit y luego responde el error HTTP, para que un rechazo nunca se pierda en un rollback.

## Consecuencias (+/−)
- **+** La inmutabilidad la garantiza la base de datos, no la disciplina del código; se prueba en `tests/test_api.py`.
- **+** Los tipos de evento inválidos se rechazan en la base.
- **−** Un usuario con acceso de escritura al archivo puede borrar los triggers; en producción se necesita además un almacenamiento WORM o permisos separados.
- **−** El enumerado cerrado no tiene un tipo para "coincidencia facial bajo el umbral"; se registra como `BIOMETRIC_INCONSISTENCY` con `details.reason = MATCH_BELOW_THRESHOLD`.

## Alternativas consideradas
- **Archivo JSONL de solo anexado:** simple, pero sin consultas ni restricciones.
- **Cadena de hashes entre registros:** detecta alteraciones, pero no las impide; queda como mejora futura.
