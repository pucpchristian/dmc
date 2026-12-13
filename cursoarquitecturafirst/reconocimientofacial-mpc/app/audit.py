"""Log de auditoría inmutable (PRINCIPIO-009, RN-016). Lo usan todos los contextos.

Cada registro lleva los 8 campos obligatorios. La tabla tiene triggers que impiden
modificarla o borrarla: aquí solo se inserta.
"""
import json
import sqlite3
import uuid

from fastapi import APIRouter, HTTPException, Query

from app import clock
from app.db import Connection
from app.models import AuditLog, EventType
from app.security import AdminSession, worker_hash

router = APIRouter(prefix="/api/audit-logs", tags=["auditoría"])

NOT_EVALUATED = "NOT_EVALUATED"


def record_event(con: sqlite3.Connection, *, tenant_id: int, event_type: EventType,
                 ip_address: str, device_info: dict, worker_id: int | None = None,
                 gps_coordinates: str = "N/A", geofence_status: str = NOT_EVALUATED,
                 details: dict | None = None) -> str:
    """Inserta un evento. No hace commit: el llamador decide la transacción."""
    salt = con.execute("SELECT salt FROM tenants WHERE id = ?", (tenant_id,)).fetchone()["salt"]
    event_id = str(uuid.uuid4())
    con.execute(
        "INSERT INTO audit_logs(event_id, tenant_id, worker_id, worker_hash, event_type,"
        " gps_coordinates, geofence_status, ip_address, device_info, details, utc_timestamp)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (event_id, tenant_id, worker_id,
         worker_hash(worker_id, salt) if worker_id is not None else None,
         event_type, gps_coordinates, geofence_status, ip_address,
         json.dumps(device_info, ensure_ascii=False, sort_keys=True),
         json.dumps(details, ensure_ascii=False, sort_keys=True) if details else None,
         clock.to_iso(clock.utc_now())),
    )
    return event_id


def reject(con: sqlite3.Connection, status_code: int, detail: str, **event) -> None:
    """Audita el intento fallido (con commit propio) y responde el error HTTP.

    Ninguna marcación fallida se descarta sin dejar rastro (PRINCIPIO-009).
    """
    with con:
        record_event(con, **event)
    raise HTTPException(status_code=status_code, detail=detail)


@router.get("", response_model=list[AuditLog])
def list_audit_logs(con: Connection, _: AdminSession, event_type: EventType | None = None,
                    worker_id: int | None = None, limit: int = Query(50, ge=1, le=200)):
    sql = ("SELECT event_id, tenant_id, worker_id, worker_hash, event_type, gps_coordinates,"
           " geofence_status, ip_address, device_info, details, utc_timestamp FROM audit_logs WHERE 1 = 1")
    params: list = []
    if event_type:
        sql += " AND event_type = ?"
        params.append(event_type)
    if worker_id is not None:
        sql += " AND worker_id = ?"
        params.append(worker_id)
    sql += " ORDER BY utc_timestamp DESC, rowid DESC LIMIT ?"
    params.append(limit)
    rows = con.execute(sql, params).fetchall()
    return [{**dict(r), "device_info": json.loads(r["device_info"]),
             "details": json.loads(r["details"]) if r["details"] else None} for r in rows]
