"""Contexto MAESTROS + CUMPLIMIENTO: trabajadores, consentimiento y enrolamiento biométrico.

- Sin consentimiento vigente no hay enrolamiento biométrico (RN-030 → HTTP 403).
- Revocar el consentimiento suspende la biometría y deriva a ZKTeco o marcación por
  supervisor, sin penalización (RN-036-A…C).
"""
import sqlite3

from fastapi import APIRouter, HTTPException, Request

from app import biometrics, clock
from app.audit import record_event
from app.db import Connection
from app.models import BiometricEnrollment, Consent, ConsentIn, ReasonIn, Worker, WorkerIn
from app.security import AdminSession, consent_hash, mask_document

router = APIRouter(prefix="/api/workers", tags=["maestros"])

SQL_WORKER = ("SELECT id, tenant_id, site_id, full_name, document_number, email, consent_status,"
              " biometric_status, biometric_delete_at FROM workers")
ADMIN_DEVICE = {"device_uuid": "web-admin", "os_version": "N/A", "app_version": "api", "model": "web"}


def find_worker(con: sqlite3.Connection, worker_id: int) -> sqlite3.Row:
    row = con.execute(SQL_WORKER + " WHERE id = ?", (worker_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    return row


def to_worker(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "tenant_id": row["tenant_id"], "site_id": row["site_id"],
            "full_name": row["full_name"], "document_number_masked": mask_document(row["document_number"]),
            "consent_status": row["consent_status"], "biometric_status": row["biometric_status"]}


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "desconocida"


@router.get("", response_model=list[Worker])
def list_workers(con: Connection, _: AdminSession, site_id: int | None = None):
    if site_id is None:
        rows = con.execute(SQL_WORKER + " ORDER BY id").fetchall()
    else:
        rows = con.execute(SQL_WORKER + " WHERE site_id = ? ORDER BY id", (site_id,)).fetchall()
    return [to_worker(r) for r in rows]


@router.get("/{worker_id}", response_model=Worker)
def get_worker(worker_id: int, con: Connection, _: AdminSession):
    return to_worker(find_worker(con, worker_id))


@router.post("", response_model=Worker, status_code=201)
def create_worker(data: WorkerIn, con: Connection, _: AdminSession):
    if data.site_id is not None and con.execute(
            "SELECT 1 FROM sites WHERE id = ? AND tenant_id = ?", (data.site_id, data.tenant_id)).fetchone() is None:
        raise HTTPException(status_code=404, detail="Sede no encontrada para esa empresa")
    try:
        with con:
            cur = con.execute(
                "INSERT INTO workers(tenant_id, site_id, full_name, document_number, email) VALUES (?,?,?,?,?)",
                (data.tenant_id, data.site_id, data.full_name, data.document_number, str(data.email)))
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Ya existe un trabajador con ese documento") from error
    return to_worker(find_worker(con, cur.lastrowid))


@router.post("/{worker_id}/consent", response_model=Consent, status_code=201)
def register_consent(worker_id: int, data: ConsentIn, con: Connection, _: AdminSession):
    find_worker(con, worker_id)
    timestamp = clock.to_iso(clock.utc_now())
    digest = consent_hash(data.privacy_policy_version, worker_id, timestamp)
    with con:
        con.execute(
            "INSERT INTO consents(worker_id, privacy_policy_version, method, consent_timestamp, consent_hash)"
            " VALUES (?,?,?,?,?)", (worker_id, data.privacy_policy_version, data.method, timestamp, digest))
        con.execute("UPDATE workers SET consent_status = 'CONSENTED' WHERE id = ?", (worker_id,))
    return {"worker_id": worker_id, "privacy_policy_version": data.privacy_policy_version,
            "consent_timestamp": timestamp, "consent_hash": digest}


@router.post("/{worker_id}/biometrics", response_model=Worker)
def enroll_biometrics(worker_id: int, data: BiometricEnrollment, con: Connection, _: AdminSession):
    worker = find_worker(con, worker_id)
    if worker["consent_status"] != "CONSENTED":
        raise HTTPException(status_code=403, detail="Sin consentimiento vigente no se puede enrolar (RN-030)")
    if worker["biometric_status"] == "DELETED" or worker["biometric_delete_at"]:
        raise HTTPException(status_code=409, detail="La biometría del trabajador está en cancelación ARCO")
    key = biometrics.new_key()
    with con:
        con.execute(
            "INSERT INTO encryption_keys(worker_id, key_material, status, created_at) VALUES (?,?, 'ACTIVE', ?)"
            " ON CONFLICT(worker_id) DO UPDATE SET key_material = excluded.key_material, status = 'ACTIVE',"
            " created_at = excluded.created_at, revoked_at = NULL",
            (worker_id, key, clock.to_iso(clock.utc_now())))
        con.execute("UPDATE workers SET reference_embedding = ?, biometric_status = 'ENROLLED' WHERE id = ?",
                    (biometrics.encrypt_embedding(key, data.reference_embedding), worker_id))
    return to_worker(find_worker(con, worker_id))


@router.post("/{worker_id}/consent-revocation", response_model=Worker)
def revoke_consent(worker_id: int, data: ReasonIn, request: Request, con: Connection, _: AdminSession):
    worker = find_worker(con, worker_id)
    if worker["consent_status"] == "REVOKED":
        raise HTTPException(status_code=409, detail="El consentimiento ya fue revocado")
    has_zkteco = worker["site_id"] is not None and con.execute(
        "SELECT has_zkteco FROM sites WHERE id = ?", (worker["site_id"],)).fetchone()["has_zkteco"]
    with con:
        con.execute(
            "UPDATE workers SET consent_status = 'REVOKED',"
            " biometric_status = CASE biometric_status WHEN 'ENROLLED' THEN 'SUSPENDED' ELSE biometric_status END"
            " WHERE id = ?", (worker_id,))
        record_event(con, tenant_id=worker["tenant_id"], worker_id=worker_id, event_type="CONSENT_REVOKED",
                     ip_address=client_ip(request), device_info=ADMIN_DEVICE,
                     details={"reason": data.reason,
                              "alternative_channel": "ZKTECO" if has_zkteco else "SUPERVISOR_MANUAL"})
    return to_worker(find_worker(con, worker_id))
