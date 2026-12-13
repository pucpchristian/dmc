"""Contexto INTEGRACIÓN: recepción ADMS Push de relojes ZKTeco (M-07, RN-011, RN-011-A/B, RN-018).

El endpoint responde "OK" de inmediato y deja el procesamiento a una tarea en segundo plano
(BackgroundTasks), imitando la cola asíncrona de la arquitectura original (Redis/BullMQ).
"""
import logging
import time
import uuid
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request
from fastapi.responses import JSONResponse, PlainTextResponse

from app import clock
from app.audit import record_event
from app.db import Connection, connect, db_path
from app.models import ZktecoDevice
from app.security import AdminSession

router = APIRouter(prefix="/api", tags=["zkteco"])
log = logging.getLogger("zkteco")

MAX_RECORDS = 5_000                     # RN-011-B
MAX_BYTES = 10 * 1024 * 1024            # RN-011-B
RATE_LIMIT_RPS = 10                     # RN-011-A
HEARTBEAT_TIMEOUT = timedelta(minutes=10)  # RN-018
DEDUP_WINDOW_SECONDS = 60               # RN-006
LIMA = timezone(timedelta(hours=-5))    # los relojes marcan hora local America/Lima
_requests: dict[str, deque[float]] = defaultdict(deque)


def reset_rate_limits() -> None:
    _requests.clear()


def _rate_limited(serial_number: str) -> bool:
    ahora = time.monotonic()
    ventana = _requests[serial_number]
    while ventana and ahora - ventana[0] >= 1:
        ventana.popleft()
    if len(ventana) >= RATE_LIMIT_RPS:
        return True
    ventana.append(ahora)
    return False


def parse_record(line: str) -> tuple[int, datetime] | None:
    """Línea ATTLOG: `PIN<TAB>AAAA-MM-DD HH:MM:SS[<TAB>...]` con hora local de Lima."""
    fields = line.split("\t")
    try:
        return int(fields[0]), datetime.strptime(fields[1].strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=LIMA)
    except (IndexError, ValueError):
        return None


def process_records(path: Path, serial_number: str, lines: list[str]) -> dict:
    """Tarea asíncrona: desduplica e inserta las marcaciones del reloj."""
    con = connect(path)
    result = {"inserted": 0, "duplicates": 0, "invalid": 0}
    try:
        site = con.execute(
            "SELECT s.id, s.tenant_id, s.latitude, s.longitude FROM zkteco_devices z"
            " JOIN sites s ON s.id = z.site_id WHERE z.serial_number = ?", (serial_number,)).fetchone()
        device_info = {"device_uuid": serial_number, "os_version": "ADMS", "app_version": "firmware",
                       "model": "ZKTeco"}
        for line in lines:
            parsed = parse_record(line)
            worker = parsed and con.execute("SELECT id FROM workers WHERE id = ? AND tenant_id = ?",
                                            (parsed[0], site["tenant_id"])).fetchone()
            if not worker:
                result["invalid"] += 1
                continue
            capture_iso = clock.to_iso(parsed[1])
            if con.execute(
                    "SELECT 1 FROM attendance_events WHERE worker_id = ? AND device_uuid = ?"
                    " AND ABS(julianday(capture_timestamp) - julianday(?)) * 86400 < ?",
                    (worker["id"], serial_number, capture_iso, DEDUP_WINDOW_SECONDS)).fetchone():
                result["duplicates"] += 1
                continue
            event_id = str(uuid.uuid4())
            with con:
                con.execute(
                    "INSERT INTO attendance_events(id, tenant_id, worker_id, site_id, source, device_uuid,"
                    " capture_timestamp, ntp_timestamp, gps_latitude, gps_longitude, gps_accuracy_meters,"
                    " distance_meters, geofence_status, sync_status)"
                    " VALUES (?,?,?,?, 'ZKTECO', ?,?,?,?,?, 0, 0, 'INSIDE_GEOFENCE', 'SYNCHRONIZED')",
                    (event_id, site["tenant_id"], worker["id"], site["id"], serial_number, capture_iso,
                     clock.to_iso(clock.utc_now()), site["latitude"], site["longitude"]))
                record_event(con, tenant_id=site["tenant_id"], worker_id=worker["id"], event_type="SUCCESS",
                             gps_coordinates=f"{site['latitude']:.6f},{site['longitude']:.6f}",
                             geofence_status="INSIDE_GEOFENCE", ip_address="adms", device_info=device_info,
                             details={"attendance_event_id": event_id, "source": "ZKTECO"})
            result["inserted"] += 1
    finally:
        con.close()
    log.info("ADMS %s: %s", serial_number, result)
    return result


@router.post("/adms/push", response_class=PlainTextResponse)
async def adms_push(request: Request, background: BackgroundTasks,
                    serial_number: str = Query(alias="SN", min_length=1, max_length=64),
                    table: str = Query("ATTLOG")):
    if _rate_limited(serial_number):
        raise HTTPException(status_code=429, detail="Demasiadas solicitudes para este reloj",
                            headers={"Retry-After": "5"})
    body = await request.body()
    lines = [line for line in body.decode("utf-8", errors="replace").splitlines() if line.strip()]
    if len(body) > MAX_BYTES or len(lines) > MAX_RECORDS:
        return JSONResponse(status_code=413, content={
            "detail": "Carga demasiado grande; envíe en bloques", "max_records_per_request": MAX_RECORDS})
    path = db_path()
    con = connect(path)  # conexión propia: este endpoint es asíncrono
    try:
        with con:
            cur = con.execute("UPDATE zkteco_devices SET last_heartbeat_at = ? WHERE serial_number = ?",
                              (clock.to_iso(clock.utc_now()), serial_number))
    finally:
        con.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=403, detail="Reloj ZKTeco no registrado")
    if table == "ATTLOG" and lines:
        background.add_task(process_records, path, serial_number, lines)
    return "OK"


@router.get("/zkteco/devices", response_model=list[ZktecoDevice], tags=["zkteco"])
def list_zkteco_devices(con: Connection, _: AdminSession):
    """RN-018: sin latido por más de 10 min → fuera de línea y contingencia móvil habilitada."""
    now = clock.utc_now()
    devices = []
    for r in con.execute("SELECT serial_number, site_id, last_heartbeat_at FROM zkteco_devices ORDER BY 1"):
        offline = r["last_heartbeat_at"] is None or now - clock.parse_iso(r["last_heartbeat_at"]) > HEARTBEAT_TIMEOUT
        devices.append({**dict(r), "mobile_contingency_enabled": offline,
                        "status": "BIOMETRIC_DEVICE_OFFLINE" if offline else "BIOMETRIC_DEVICE_ONLINE"})
    return devices
