"""Contexto ASISTENCIA: marcación facial móvil (M-01…M-04).

Orden de validación de POST /api/attendance/mark:
  1. Sesión del supervisor y dispositivo vinculado (M-10, RN-012)       → 401 / 403
  2. Trabajador con consentimiento y biometría enrolada (RN-030-A)       → 403
  3. Anti-fraude: root, jailbreak, ubicación simulada (RN-003, B, C)     → 422
  4. Prueba de vida y coincidencia facial 1:1 (RN-001A, B, C)            → 422
  5. Sello de tiempo confiable (RN-004, RN-020)                          → 422
  6. Idempotencia en ventana de 60 s (RN-006)                            → 200 duplicado
  7. Geocerca Haversine + epsilon y vigencia de 72 h (RN-002, 017, 019)  → 201
Todo intento, aceptado o rechazado, queda en audit_logs (RN-016).
"""
import sqlite3
import uuid
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request, Response

from app import biometrics, clock, geofence
from app.audit import record_event, reject
from app.db import Connection
from app.models import MarkAttendanceIn, MarkAttendanceOut, ReasonIn
from app.security import AdminSession, SupervisorSession
from app.sites import find_site
from app.supervisors import device_authorized
from app.workers import ADMIN_DEVICE, client_ip

router = APIRouter(prefix="/api/attendance", tags=["marcación"])

DEDUP_WINDOW_SECONDS = 60                # RN-006
OFFLINE_VALIDITY = timedelta(hours=72)   # RN-019
MAX_CLOCK_OFFSET = timedelta(seconds=5)  # RN-020: |offset_calibrado| ≤ 5 s
EVENT_BY_GEOFENCE = {geofence.INSIDE: "SUCCESS", geofence.OUTSIDE: "OUTSIDE_GEOFENCE",
                     geofence.UNCERTAIN: "UNCERTAIN_GEOLOCATION"}


def _server_match_score(con: sqlite3.Connection, worker: sqlite3.Row, embedding: list[float]) -> float:
    """RN-001C: re-verificación en el servidor contra el vector de referencia cifrado."""
    key = con.execute("SELECT key_material FROM encryption_keys WHERE worker_id = ? AND status = 'ACTIVE'",
                      (worker["id"],)).fetchone()
    if key is None or key["key_material"] is None or worker["reference_embedding"] is None:
        raise HTTPException(status_code=409, detail="La biometría de referencia no está disponible")
    reference = biometrics.decrypt_embedding(key["key_material"], worker["reference_embedding"])
    try:
        return round(biometrics.cosine_similarity(reference, embedding), 4)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.post("/mark", response_model=MarkAttendanceOut, status_code=201)
def mark_attendance(data: MarkAttendanceIn, request: Request, response: Response, con: Connection,
                    session: SupervisorSession,
                    x_device_uuid: Annotated[str, Header(min_length=1, max_length=64)]):
    tenant_id = session["tenant_id"]
    gps_text = f"{data.gps.latitude:.6f},{data.gps.longitude:.6f}"
    audit = {"tenant_id": tenant_id, "ip_address": client_ip(request), "gps_coordinates": gps_text,
             "device_info": {"device_uuid": x_device_uuid, **data.device_info.model_dump()}}

    # 1. Dispositivo: debe ser el de la sesión y seguir autorizado (RN-012, RN-012-B)
    if x_device_uuid != session["device_uuid"] or not device_authorized(con, int(session["sub"]), x_device_uuid):
        reject(con, 403, "Dispositivo no autorizado", event_type="DEVICE_UNAUTHORIZED", **audit)

    worker = con.execute(
        "SELECT id, tenant_id, consent_status, biometric_status, reference_embedding FROM workers WHERE id = ?",
        (data.worker_id,)).fetchone()
    if worker is None or worker["tenant_id"] != tenant_id:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    site = find_site(con, data.site_id)
    if site["tenant_id"] != tenant_id:
        raise HTTPException(status_code=404, detail="Sede no encontrada")
    audit["worker_id"] = worker["id"]

    # 2. Consentimiento y enrolamiento (RN-030-A: sin ellos solo ZKTeco o marcación manual)
    if worker["consent_status"] != "CONSENTED" or worker["biometric_status"] != "ENROLLED":
        reject(con, 403, "El trabajador no tiene consentimiento vigente o biometría enrolada;"
               " use ZKTeco o marcación manual", event_type="WORKER_NOT_ENROLLED",
               details={"consent_status": worker["consent_status"],
                        "biometric_status": worker["biometric_status"]}, **audit)

    # 3. Anti-fraude (M-03)
    if data.integrity.is_rooted:
        reject(con, 422, "Dispositivo con root detectado", event_type="ROOT_DETECTED", **audit)
    if data.integrity.is_jailbroken:
        reject(con, 422, "Dispositivo con jailbreak detectado", event_type="JAILBREAK_DETECTED", **audit)
    if data.gps.is_mock_provider:
        reject(con, 422, "Ubicación simulada detectada", event_type="FAKE_LOCATION_DETECTED",
               details={"declared_coordinates": gps_text}, **audit)

    # 4. Prueba de vida y reconocimiento facial 1:1 (M-01)
    liveness = data.liveness
    if liveness.score < biometrics.LIVENESS_MIN_SCORE or liveness.duration_ms > biometrics.LIVENESS_MAX_MS:
        reject(con, 422, "Prueba de vida fallida (score ≥ 0.95 en ≤ 5 s)", event_type="LIVENESS_FAILED",
               details=liveness.model_dump(), **audit)
    if data.client_match_score < biometrics.MATCH_MIN_SCORE:
        reject(con, 422, "El rostro no coincide con la referencia (match ≥ 0.92)",
               event_type="BIOMETRIC_INCONSISTENCY",
               details={"reason": "MATCH_BELOW_THRESHOLD", "client_match_score": data.client_match_score},
               **audit)
    server_score = None
    if data.face_embedding is not None:
        server_score = _server_match_score(con, worker, data.face_embedding)
        if (abs(data.client_match_score - server_score) > biometrics.MAX_SCORE_DIFFERENCE
                or server_score < biometrics.MATCH_MIN_SCORE):
            reject(con, 422, "Inconsistencia biométrica entre cliente y servidor",
                   event_type="BIOMETRIC_INCONSISTENCY",
                   details={"client_match_score": data.client_match_score, "server_match_score": server_score},
                   **audit)

    # 5. Sello de tiempo: la captura no puede venir del futuro más allá del offset tolerado
    now = clock.utc_now()
    capture = data.capture_timestamp.astimezone(now.tzinfo)
    if capture - now > MAX_CLOCK_OFFSET:
        reject(con, 422, "Hora de captura no confiable", event_type="UNTRUSTWORTHY_TIME",
               details={"capture_timestamp": clock.to_iso(capture), "server_timestamp": clock.to_iso(now)},
               **audit)
    capture_iso = clock.to_iso(capture)

    # 6. Idempotencia: misma terna trabajador + dispositivo + hora (±60 s) → no se duplica
    existing = con.execute(
        "SELECT id, geofence_status, sync_status, distance_meters, server_match_score, ntp_timestamp"
        " FROM attendance_events WHERE worker_id = ? AND device_uuid = ?"
        " AND ABS(julianday(capture_timestamp) - julianday(?)) * 86400 < ?",
        (worker["id"], x_device_uuid, capture_iso, DEDUP_WINDOW_SECONDS)).fetchone()
    if existing is not None:
        response.status_code = 200
        return {"status": "DUPLICATE_IGNORED", "event_id": existing["id"],
                "geofence_status": existing["geofence_status"], "sync_status": existing["sync_status"],
                "distance_meters": existing["distance_meters"], "server_match_score": existing["server_match_score"],
                "processed_at": existing["ntp_timestamp"], "duplicate": True}

    # 7. Geocerca y vigencia offline
    distance = round(geofence.haversine_m(site["latitude"], site["longitude"],
                                          data.gps.latitude, data.gps.longitude), 2)
    geofence_status = geofence.evaluate(distance, site["geofence_radius_meters"], data.gps.accuracy_meters)
    sync_status = "SYNCHRONIZED"
    if geofence_status == geofence.UNCERTAIN or now - capture > OFFLINE_VALIDITY:
        sync_status = "REQUIRES_MANUAL_APPROVAL"  # RN-002-B / RN-019
    accuracies = data.attempt_accuracies or [data.gps.accuracy_meters]
    event_id = str(uuid.uuid4())
    ntp_iso = clock.to_iso(now)
    with con:  # transacción: marcación y auditoría van juntas
        con.execute(
            "INSERT INTO attendance_events(id, tenant_id, worker_id, site_id, source, device_uuid,"
            " capture_timestamp, ntp_timestamp, gps_latitude, gps_longitude, gps_accuracy_meters,"
            " distance_meters, geofence_status, sync_status, liveness_score, client_match_score,"
            " server_match_score, attempt_count) VALUES (?,?,?,?, 'MOBILE', ?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (event_id, tenant_id, worker["id"], site["id"], x_device_uuid, capture_iso, ntp_iso,
             data.gps.latitude, data.gps.longitude, data.gps.accuracy_meters, distance, geofence_status,
             sync_status, liveness.score, data.client_match_score, server_score, len(accuracies)))
        record_event(con, event_type=EVENT_BY_GEOFENCE[geofence_status], geofence_status=geofence_status,
                     details={"attendance_event_id": event_id, "distance_meters": distance,
                              "attempt_count": len(accuracies), "gps_accuracies": accuracies,
                              "sync_status": sync_status}, **audit)
    status = "SUCCESS" if sync_status == "SYNCHRONIZED" and geofence_status == geofence.INSIDE else (
        sync_status if sync_status != "SYNCHRONIZED" else geofence_status)
    return {"status": status, "event_id": event_id, "geofence_status": geofence_status,
            "sync_status": sync_status, "distance_meters": distance, "server_match_score": server_score,
            "processed_at": ntp_iso}


@router.post("/{event_id}/approve", response_model=MarkAttendanceOut)
def approve_attendance(event_id: str, data: ReasonIn, request: Request, con: Connection, _: AdminSession):
    """El Administrador libera una marcación REQUIRES_MANUAL_APPROVAL con justificación."""
    row = con.execute("SELECT * FROM attendance_events WHERE id = ?", (event_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Marcación no encontrada")
    if row["sync_status"] != "REQUIRES_MANUAL_APPROVAL":
        raise HTTPException(status_code=409, detail="La marcación no requiere aprobación manual")
    with con:
        cur = con.execute("UPDATE attendance_events SET sync_status = 'SYNCHRONIZED'"
                          " WHERE id = ? AND sync_status = 'REQUIRES_MANUAL_APPROVAL'", (event_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=409, detail="La marcación cambió de estado; vuelve a intentarlo")
        record_event(con, tenant_id=row["tenant_id"], worker_id=row["worker_id"], event_type="SUCCESS",
                     gps_coordinates=f"{row['gps_latitude']:.6f},{row['gps_longitude']:.6f}",
                     geofence_status=row["geofence_status"], ip_address=client_ip(request),
                     device_info=ADMIN_DEVICE,
                     details={"attendance_event_id": event_id, "manual_approval": True,
                              "justification": data.reason})
    return {"status": "APPROVED", "event_id": event_id, "geofence_status": row["geofence_status"],
            "sync_status": "SYNCHRONIZED", "distance_meters": row["distance_meters"],
            "server_match_score": row["server_match_score"], "processed_at": clock.to_iso(clock.utc_now())}
