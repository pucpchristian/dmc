"""Contexto CUMPLIMIENTO: derechos ARCO y retención (Ley N.° 29733, M-09).

- Toda solicitud ARCO verifica la identidad del titular: DNI + OTP + biometría ≥ 0.92 (RN-037).
  Sin verificación → HTTP 401 y evento ARCO_IDENTITY_UNVERIFIED.
- Cancelación (RN-033): la biometría queda suspendida de inmediato; a las 24 h se revoca la
  clave AES-256 (crypto-shred) y se marca deleted; a los 30 días se elimina físicamente.
  El log de auditoría se conserva con worker_hash (RN-033-D).
- `apply_retention` ejecuta los pasos vencidos; se corre con scripts/apply_retention.py.
"""
import hmac
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Request

from app import biometrics, clock
from app.audit import record_event, reject
from app.db import Connection
from app.models import ArcoRequestIn, ArcoResponse, IdentityVerificationIn, OtpRequestIn, OtpRequestOut
from app.security import mask_email, sha256_hex
from app.workers import ADMIN_DEVICE, client_ip, find_worker

router = APIRouter(prefix="/api/arco", tags=["cumplimiento"])

OTP_TTL = timedelta(minutes=10)
BIOMETRIC_DELETE_DELAY = timedelta(hours=24)  # RN-033-A / RN-033-B
PHYSICAL_PURGE_DELAY = timedelta(days=30)     # RN-033-C
SYSTEM_DEVICE = {"device_uuid": "system-retention-job", "os_version": "N/A", "app_version": "job", "model": "server"}


def _otp_hash(worker_id: int, otp: str) -> str:
    return sha256_hex(f"{worker_id}:{otp}")


@router.post("/otp", response_model=OtpRequestOut, status_code=201)
def request_otp(data: OtpRequestIn, con: Connection):
    """Emite un OTP de 6 dígitos para el titular (en producción se envía al correo corporativo)."""
    worker = find_worker(con, data.worker_id)
    otp = f"{secrets.randbelow(10**6):06d}"
    expires = clock.utc_now() + OTP_TTL
    with con:
        con.execute("INSERT INTO arco_otps(worker_id, otp_hash, expires_at) VALUES (?,?,?)",
                    (worker["id"], _otp_hash(worker["id"], otp), clock.to_iso(expires)))
    return {"sent_to": mask_email(worker["email"]), "expires_at": clock.to_iso(expires), "simulated_otp": otp}


def _identity_verified(con: sqlite3.Connection, worker: sqlite3.Row, proof: IdentityVerificationIn) -> bool:
    otp = con.execute(
        "SELECT id FROM arco_otps WHERE worker_id = ? AND otp_hash = ? AND used = 0 AND expires_at > ?",
        (worker["id"], _otp_hash(worker["id"], proof.otp_code), clock.to_iso(clock.utc_now()))).fetchone()
    if otp is not None:
        with con:  # un OTP sirve una sola vez, aunque falle otra parte de la verificación
            con.execute("UPDATE arco_otps SET used = 1 WHERE id = ?", (otp["id"],))
    return (otp is not None
            and hmac.compare_digest(proof.document_number, worker["document_number"])
            and proof.biometric_match_score >= biometrics.MATCH_MIN_SCORE)


def _access(con: sqlite3.Connection, worker: sqlite3.Row) -> tuple[str, dict]:
    """RN-031: entrega todos los datos del titular en formato estructurado."""
    consents = con.execute("SELECT privacy_policy_version, method, consent_timestamp, consent_hash"
                           " FROM consents WHERE worker_id = ? ORDER BY id", (worker["id"],)).fetchall()
    attendance = con.execute(
        "SELECT a.ntp_timestamp, s.name AS site_name, a.source, a.geofence_status, a.sync_status"
        " FROM attendance_events a JOIN sites s ON s.id = a.site_id WHERE a.worker_id = ?"
        " ORDER BY a.ntp_timestamp DESC", (worker["id"],)).fetchall()
    audit_count = con.execute("SELECT COUNT(*) FROM audit_logs WHERE worker_id = ?", (worker["id"],)).fetchone()[0]
    return "DATA_EXPORTED", {
        "worker": {k: worker[k] for k in ("id", "full_name", "document_number", "email", "site_id",
                                          "consent_status", "biometric_status")},
        "consents": [dict(c) for c in consents],
        "attendance_events": [dict(a) for a in attendance],
        "audit_events_count": audit_count,
    }


@router.post("/operations", response_model=ArcoResponse)
def arco_operation(data: ArcoRequestIn, request: Request, con: Connection):
    worker = find_worker(con, data.worker_id)
    audit = {"tenant_id": worker["tenant_id"], "worker_id": worker["id"], "ip_address": client_ip(request),
             "device_info": ADMIN_DEVICE}
    if not _identity_verified(con, worker, data.identity_verification):
        reject(con, 401, "No se pudo verificar la identidad del titular", event_type="ARCO_IDENTITY_UNVERIFIED",
               details={"request_type": data.request_type}, **audit)

    now = clock.utc_now()
    request_id = f"arco-{uuid.uuid4().hex[:12]}"
    with con:
        if data.request_type == "ACCESS":
            action, details = _access(con, worker)
        elif data.request_type == "RECTIFICATION":  # RN-032
            changes = {k: v for k, v in (("full_name", data.new_full_name),
                                         ("email", str(data.new_email) if data.new_email else None)) if v}
            if not changes:
                raise HTTPException(status_code=422, detail="Indique new_full_name o new_email para rectificar")
            for column, value in changes.items():  # columnas de una lista fija
                con.execute(f"UPDATE workers SET {column} = ? WHERE id = ?", (value, worker["id"]))
            record_event(con, event_type="ARCO_RECTIFICATION", details={"fields": sorted(changes)}, **audit)
            action, details = "DATA_RECTIFIED", {"fields": sorted(changes)}
        elif data.request_type == "CANCELLATION":  # RN-033
            if worker["biometric_delete_at"] or worker["biometric_status"] == "DELETED":
                raise HTTPException(status_code=409, detail="La cancelación ya está en curso")
            delete_at, purge_at = now + BIOMETRIC_DELETE_DELAY, now + PHYSICAL_PURGE_DELAY
            con.execute(
                "UPDATE workers SET consent_status = 'REVOKED',"
                " biometric_status = CASE biometric_status WHEN 'ENROLLED' THEN 'SUSPENDED' ELSE biometric_status END,"
                " biometric_delete_at = ?, purge_at = ? WHERE id = ?",
                (clock.to_iso(delete_at), clock.to_iso(purge_at), worker["id"]))
            details = {"deleted_at": clock.to_iso(delete_at), "key_revocation_at": clock.to_iso(delete_at),
                       "physical_purge_scheduled_at": clock.to_iso(purge_at)}
            record_event(con, event_type="ARCO_CANCELLATION", details=details, **audit)
            action = "CRYPTO_SHRED_SCHEDULED"
        else:  # OPPOSITION, RN-034: se suspende la biometría y se deriva al flujo alterno sin penalización
            con.execute(
                "UPDATE workers SET biometric_status ="
                " CASE biometric_status WHEN 'ENROLLED' THEN 'SUSPENDED' ELSE biometric_status END WHERE id = ?",
                (worker["id"],))
            details = {"alternative_channel": "ZKTECO_OR_SUPERVISOR_MANUAL"}
            record_event(con, event_type="ARCO_OPPOSITION", details=details, **audit)
            action = "BIOMETRIC_PROCESSING_SUSPENDED"
        con.execute("INSERT INTO arco_requests(id, worker_id, request_type, action_taken, created_at)"
                    " VALUES (?,?,?,?,?)", (request_id, worker["id"], data.request_type, action, clock.to_iso(now)))
    return {"status": "PROCESSED", "request_id": request_id, "action_taken": action, "details": details}


def _pseudonymize_audit(con: sqlite3.Connection, worker_id: int) -> None:
    """RN-033-D: el log conserva solo worker_hash (el trigger permite únicamente este cambio)."""
    con.execute("UPDATE audit_logs SET worker_id = NULL WHERE worker_id = ?", (worker_id,))


def apply_retention(con: sqlite3.Connection, now: datetime | None = None) -> dict:
    """Ejecuta los pasos vencidos de crypto-shred. Es idempotente: se puede correr cada hora."""
    now_iso = clock.to_iso(now or clock.utc_now())
    result = {"keys_revoked": 0, "embeddings_purged": 0}
    due = con.execute("SELECT id, tenant_id FROM workers WHERE biometric_delete_at <= ?"
                      " AND biometric_status != 'DELETED'", (now_iso,)).fetchall()
    for worker in due:
        with con:  # RN-033-A + RN-033-B: deleted_at y revocación atómica de la clave
            con.execute("UPDATE encryption_keys SET key_material = NULL, status = 'REVOKED', revoked_at = ?"
                        " WHERE worker_id = ?", (now_iso, worker["id"]))
            con.execute("UPDATE workers SET biometric_status = 'DELETED', biometric_deleted_at = ? WHERE id = ?",
                        (now_iso, worker["id"]))
            record_event(con, tenant_id=worker["tenant_id"], worker_id=worker["id"], event_type="DATA_PURGED",
                         ip_address="127.0.0.1", device_info=SYSTEM_DEVICE, details={"stage": "KEY_REVOKED"})
            _pseudonymize_audit(con, worker["id"])
        result["keys_revoked"] += 1
    purge = con.execute("SELECT id, tenant_id FROM workers WHERE purge_at <= ? AND biometric_status = 'DELETED'"
                        " AND reference_embedding IS NOT NULL", (now_iso,)).fetchall()
    for worker in purge:
        with con:  # RN-033-C: eliminación física de los datos cifrados
            con.execute("UPDATE workers SET reference_embedding = NULL WHERE id = ?", (worker["id"],))
            con.execute("DELETE FROM encryption_keys WHERE worker_id = ?", (worker["id"],))
            record_event(con, tenant_id=worker["tenant_id"], worker_id=worker["id"], event_type="DATA_PURGED",
                         ip_address="127.0.0.1", device_info=SYSTEM_DEVICE, details={"stage": "PHYSICAL_DELETE"})
            _pseudonymize_audit(con, worker["id"])
        result["embeddings_purged"] += 1
    return result
