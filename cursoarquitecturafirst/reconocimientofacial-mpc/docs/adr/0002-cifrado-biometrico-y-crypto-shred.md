# ADR 0002: Cifrado de vectores faciales y crypto-shred con una clave por trabajador

## Estado
Propuesto.

## Fecha
2026-12-12.

## Contexto
PRINCIPIO-003 y RN-009 exigen AES-256 en reposo para vectores y fotos faciales. RN-033 exige que, ante una cancelación ARCO, la biometría quede inaccesible a las 24 h con revocación **inmediata y atómica** de la clave (RN-033-B), y que los datos cifrados se eliminen físicamente a los 30 días (RN-033-C), conservando la auditoría con `worker_hash` durante 5 años (RN-033-D) y la identidad legal mínima (RN-033-E). En producción esto lo resuelve un KMS (Cloud KMS / Vault), que no está disponible en el entorno local.

## Decisión
- Cifrar `reference_embedding` con **AES-256-GCM** (`cryptography`) usando una clave de 32 bytes **por trabajador**.
- Guardar las claves en la tabla `encryption_keys`, que actúa como **KMS simulado**. El servidor MCP de base de datos no puede leer esa tabla.
- La cancelación ARCO suspende la biometría de inmediato y programa dos fechas: `biometric_delete_at` (+24 h) y `purge_at` (+30 días).
- `scripts/apply_retention.py` ejecuta `apply_retention`: a las 24 h borra el material de la clave (`key_material = NULL`, estado `REVOKED`), marca la biometría `DELETED`, registra `DATA_PURGED` y seudonimiza la auditoría; a los 30 días borra el vector cifrado y la fila de la clave.
- El DNI y el nombre se conservan (identidad legal mínima, RN-033-E).

## Consecuencias (+/−)
- **+** Revocar una sola clave vuelve ilegible el vector aunque el archivo SQLite se copie (crypto-shred real).
- **+** Las fechas programadas hacen el proceso auditable y repetible; `apply_retention` es idempotente.
- **−** Clave y dato viven en el mismo archivo: un atacante con la base completa antes de la revocación puede descifrar. En producción las claves deben ir a un KMS y la base debe cifrarse a nivel de volumen.
- **−** La revocación depende de que el job se ejecute (programarlo cada hora en producción).

## Alternativas consideradas
- **Una clave maestra para toda la base:** más simple, pero impide el borrado criptográfico de un solo trabajador.
- **Borrar el vector directamente sin clave por trabajador:** cumple el borrado, pero no el cifrado en reposo ni la revocación atómica que pide RN-033-B.
