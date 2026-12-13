# ADR 0004: Acceso al dashboard y a la App con tokens firmados (HMAC) de 12 h

## Estado
Propuesto.

## Fecha
2026-12-12.

## Contexto
PRINCIPIO-002 y RN-007 prohíben el formulario usuario/contraseña en el dashboard: el acceso es por un token de sesión firmado con vigencia máxima de 12 h. M-10 y RN-012 exigen que el supervisor se autentique con PIN + biometría y que la marcación salga de su dispositivo vinculado. PRINCIPIO-007 prohíbe secretos en el código.

## Decisión
- Tokens propios `carga.firma` con HMAC-SHA256 (`app/security.py`), con `sub`, `scope` (`admin` o `supervisor`) y `exp`. `sign_token` rechaza vigencias mayores a 12 h.
- El Administrador recibe un **enlace** `?token=…` emitido por `scripts/issue_token.py`; la pantalla lo lee de la URL.
- El supervisor obtiene su token en `POST /api/supervisors/session` tras validar PIN (PBKDF2, 200 000 iteraciones), biometría de la plataforma y `X-Device-UUID` igual a su dispositivo **primario** autorizado. El token incluye el `device_uuid` y la marcación lo vuelve a comparar.
- El secreto se lee de `FACIAL_TOKEN_SECRET` o, si no existe, se genera una vez en `data/.token_secret` (ignorado por git y bloqueado para los agentes).

## Consecuencias (+/−)
- **+** Sin dependencias extra y fácil de probar (tokens vencidos, de otro alcance o mal firmados → 401).
- **+** Un token de supervisor robado no sirve desde otro dispositivo.
- **−** No hay revocación individual de tokens antes de que venzan (requeriría una lista de revocación).
- **−** La activación del dispositivo de respaldo con OTP (RN-012-A) no está implementada: hoy solo se acepta el primario.

## Alternativas consideradas
- **JWT con PyJWT:** estándar y equivalente, pero añade una dependencia para un formato que aquí no se intercambia con terceros.
- **Usuario y contraseña:** prohibido por PRINCIPIO-002.
