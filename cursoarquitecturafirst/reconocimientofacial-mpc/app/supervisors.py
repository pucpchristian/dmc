"""Contexto ASISTENCIA: autenticación primaria del supervisor (M-10) y vinculación de dispositivo (RN-012).

El supervisor se autentica con PIN de 4 dígitos + biometría de la plataforma. Además, el
`X-Device-UUID` debe ser su dispositivo primario autorizado. Solo entonces recibe un token
de sesión (12 h) ligado a ese dispositivo.
"""
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request

from app import clock
from app.audit import reject
from app.db import Connection
from app.models import SupervisorSession, SupervisorSessionIn
from app.security import SCOPE_SUPERVISOR, TOKEN_TTL, check_pin, sign_token
from app.workers import client_ip

router = APIRouter(prefix="/api/supervisors", tags=["marcación"])


def device_authorized(con: sqlite3.Connection, supervisor_id: int, device_uuid: str) -> bool:
    return con.execute(
        "SELECT 1 FROM devices WHERE supervisor_id = ? AND primary_device_uuid = ? AND status = 'AUTHORIZED'",
        (supervisor_id, device_uuid)).fetchone() is not None


@router.post("/session", response_model=SupervisorSession)
def open_session(data: SupervisorSessionIn, request: Request, con: Connection,
                 x_device_uuid: Annotated[str, Header(min_length=1, max_length=64)]):
    supervisor = con.execute("SELECT id, tenant_id, pin_salt, pin_hash FROM supervisors WHERE id = ?",
                             (data.supervisor_id,)).fetchone()
    if (supervisor is None or not data.platform_biometric_ok
            or not check_pin(data.pin, supervisor["pin_salt"], supervisor["pin_hash"])):
        raise HTTPException(status_code=401, detail="Autenticación del supervisor fallida (PIN + biometría, M-10)")
    if not device_authorized(con, supervisor["id"], x_device_uuid):
        reject(con, 403, "Dispositivo no autorizado",
               tenant_id=supervisor["tenant_id"], event_type="DEVICE_UNAUTHORIZED",
               ip_address=client_ip(request), device_info={"device_uuid": x_device_uuid},
               details={"supervisor_id": supervisor["id"], "stage": "SESSION"})
    now = clock.utc_now()
    token = sign_token(str(supervisor["id"]), SCOPE_SUPERVISOR, now=now,
                       extra={"device_uuid": x_device_uuid, "tenant_id": supervisor["tenant_id"]})
    return {"session_token": token, "supervisor_id": supervisor["id"], "device_uuid": x_device_uuid,
            "expires_at": clock.to_iso(now + TOKEN_TTL)}
