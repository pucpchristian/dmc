"""Contexto MONITOREO: marcaciones para el mapa GPS (M-05, RN-007, RN-008, RN-013).

Se accede con un token de sesión firmado (sin usuario/contraseña, PRINCIPIO-002).
"""
from datetime import timedelta

from fastapi import APIRouter, HTTPException
from pydantic import AwareDatetime

from app import clock
from app.db import Connection
from app.models import DashboardResponse, GeofenceStatus
from app.security import AdminSession

router = APIRouter(prefix="/api/dashboard", tags=["monitoreo"])

MAX_RECORDS = 10_000  # RN-013
PIN_COLOR = {"INSIDE_GEOFENCE": "GREEN", "OUTSIDE_GEOFENCE": "RED", "UNCERTAIN_GEOLOCATION": "AMBER"}


@router.get("/attendance", response_model=DashboardResponse)
def dashboard_attendance(con: Connection, _: AdminSession,
                         start_date: AwareDatetime | None = None, end_date: AwareDatetime | None = None,
                         worker_id: int | None = None, site_id: int | None = None,
                         geofence_status: GeofenceStatus | None = None):
    end = end_date or clock.utc_now()
    start = start_date or end - timedelta(days=7)
    if start > end:
        raise HTTPException(status_code=422, detail="La fecha inicial no puede ser mayor que la final")
    sql = """
        SELECT a.id, a.worker_id, w.full_name, a.site_id, s.name AS site_name, s.latitude, s.longitude,
               s.geofence_radius_meters, a.gps_latitude, a.gps_longitude, a.distance_meters,
               a.geofence_status, a.sync_status, a.source, a.ntp_timestamp
        FROM attendance_events a
        JOIN workers w ON w.id = a.worker_id
        JOIN sites s ON s.id = a.site_id
        WHERE a.ntp_timestamp BETWEEN ? AND ?"""
    params: list = [clock.to_iso(start), clock.to_iso(end)]
    for column, value in (("a.worker_id", worker_id), ("a.site_id", site_id),
                          ("a.geofence_status", geofence_status)):
        if value is not None:
            sql += f" AND {column} = ?"  # el nombre de columna es fijo; el valor va parametrizado
            params.append(value)
    sql += " ORDER BY a.ntp_timestamp DESC LIMIT ?"
    params.append(MAX_RECORDS)
    data = [{
        "event_id": r["id"], "worker_id": r["worker_id"], "worker_full_name": r["full_name"],
        "site_id": r["site_id"], "site_name": r["site_name"],
        "site_centroid": {"latitude": r["latitude"], "longitude": r["longitude"]},
        "geofence_radius_meters": r["geofence_radius_meters"],
        "captured_location": {"latitude": r["gps_latitude"], "longitude": r["gps_longitude"]},
        "distance_meters": r["distance_meters"], "geofence_status": r["geofence_status"],
        "sync_status": r["sync_status"], "source": r["source"],
        "pin_color": PIN_COLOR[r["geofence_status"]], "timestamp_utc": r["ntp_timestamp"],
    } for r in con.execute(sql, params).fetchall()]
    count = {status: sum(d["geofence_status"] == status for d in data) for status in PIN_COLOR}
    return {"total_records": len(data), "inside": count["INSIDE_GEOFENCE"],
            "outside": count["OUTSIDE_GEOFENCE"], "uncertain": count["UNCERTAIN_GEOLOCATION"], "data": data}
