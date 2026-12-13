"""Pruebas de cumplimiento Ley 29733: ARCO con verificación de identidad y crypto-shred."""
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from app import clock
from app.compliance import apply_retention
from app.db import connect


def otp(client, worker_id: int = 1) -> str:
    r = client.post("/api/arco/otp", json={"worker_id": worker_id})
    assert r.status_code == 201
    assert r.json()["sent_to"] == "a***@example.com" or worker_id != 1
    return r.json()["simulated_otp"]


def solicitud(client, request_type: str, worker_id: int = 1, documento: str = "00000001",
              score: float = 0.96, codigo: str | None = None, **extra):
    return client.post("/api/arco/operations", json={
        "request_type": request_type, "worker_id": worker_id, **extra,
        "identity_verification": {"document_number": documento, "otp_code": codigo or otp(client, worker_id),
                                  "biometric_match_score": score}})


def eventos(db, event_type: str) -> list[sqlite3.Row]:
    with sqlite3.connect(db) as con:
        con.row_factory = sqlite3.Row
        return con.execute("SELECT * FROM audit_logs WHERE event_type = ?", (event_type,)).fetchall()


@pytest.mark.parametrize("cambios", [{"documento": "00000002"}, {"score": 0.80}, {"codigo": "000000"}])
def test_arco_sin_identidad_verificada_responde_401_y_audita(client, db, cambios):
    r = solicitud(client, "ACCESS", **cambios)
    assert r.status_code == 401
    assert len(eventos(db, "ARCO_IDENTITY_UNVERIFIED")) == 1


def test_otp_solo_sirve_una_vez(client):
    codigo = otp(client)
    assert solicitud(client, "ACCESS", codigo=codigo).status_code == 200
    assert solicitud(client, "ACCESS", codigo=codigo).status_code == 401


def test_acceso_entrega_todos_los_datos_del_titular(client):
    r = solicitud(client, "ACCESS")
    assert r.status_code == 200
    datos = r.json()["details"]
    assert datos["worker"]["document_number"] == "00000001"
    assert datos["consents"][0]["privacy_policy_version"] == "v1.0"
    assert len(datos["attendance_events"]) == 2


def test_rectificacion_corrige_y_audita(client, db, admin):
    r = solicitud(client, "RECTIFICATION", new_full_name="Ana Sintética Ruiz Corregida")
    assert r.status_code == 200
    assert client.get("/api/workers/1", headers=admin).json()["full_name"] == "Ana Sintética Ruiz Corregida"
    assert len(eventos(db, "ARCO_RECTIFICATION")) == 1


def test_rectificacion_sin_campos_es_invalida(client):
    assert solicitud(client, "RECTIFICATION").status_code == 422


def test_oposicion_suspende_biometria_sin_penalizar(client, admin):
    r = solicitud(client, "OPPOSITION")
    assert r.json()["action_taken"] == "BIOMETRIC_PROCESSING_SUSPENDED"
    assert client.get("/api/workers/1", headers=admin).json()["biometric_status"] == "SUSPENDED"


def test_cancelacion_programa_crypto_shred(client, admin):
    r = solicitud(client, "CANCELLATION")
    assert r.status_code == 200
    detalle = r.json()["details"]
    eliminacion = clock.parse_iso(detalle["deleted_at"])
    purga = clock.parse_iso(detalle["physical_purge_scheduled_at"])
    assert purga - eliminacion == timedelta(days=30) - timedelta(hours=24)
    trabajador = client.get("/api/workers/1", headers=admin).json()
    assert trabajador["biometric_status"] == "SUSPENDED"  # inaccesible para marcar desde ya
    assert solicitud(client, "CANCELLATION").status_code == 409


def test_retencion_revoca_clave_a_las_24_h_y_purga_a_los_30_dias(client, db):
    solicitud(client, "CANCELLATION")
    ahora = datetime.now(UTC)
    con = connect(db)
    try:
        assert apply_retention(con, ahora + timedelta(hours=23)) == {"keys_revoked": 0, "embeddings_purged": 0}
        assert apply_retention(con, ahora + timedelta(hours=25)) == {"keys_revoked": 1, "embeddings_purged": 0}
        clave = con.execute("SELECT key_material, status FROM encryption_keys WHERE worker_id = 1").fetchone()
        assert clave["key_material"] is None and clave["status"] == "REVOKED"
        # RN-033-D: el log se conserva, pero solo con worker_hash
        assert con.execute("SELECT COUNT(*) FROM audit_logs WHERE worker_id = 1").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM audit_logs WHERE worker_hash IS NOT NULL"
                           " AND worker_id IS NULL").fetchone()[0] >= 3
        assert apply_retention(con, ahora + timedelta(days=31)) == {"keys_revoked": 0, "embeddings_purged": 1}
        assert con.execute("SELECT reference_embedding FROM workers WHERE id = 1").fetchone()[0] is None
        # RN-033-E: la identidad legal mínima se conserva
        assert con.execute("SELECT document_number FROM workers WHERE id = 1").fetchone()[0] == "00000001"
        assert apply_retention(con, ahora + timedelta(days=32)) == {"keys_revoked": 0, "embeddings_purged": 0}
    finally:
        con.close()
    assert len(eventos(db, "DATA_PURGED")) == 2
