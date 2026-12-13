"""Pruebas de la API: maestros, sesión del supervisor, marcación, dashboard y auditoría.

Datos sintéticos de scripts/create_db.py: sede 1 en (-12.0, -77.0) con ZKTeco; trabajadores
1-3 con consentimiento y biometría; 4 con consentimiento sin biometría; 5 PENDING_CONSENT.
"""
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from app.security import SCOPE_ADMIN, sign_token
from scripts.create_db import synthetic_embedding
from tests.conftest import DEVICE, TEST_PIN


def marcacion(**cambios) -> dict:
    """Marcación válida dentro de la geocerca (≈ 11 m del centroide de la sede 1)."""
    datos = {
        "worker_id": 1, "site_id": 1,
        "capture_timestamp": datetime.now(UTC).isoformat(),
        "gps": {"latitude": -12.0001, "longitude": -77.0, "accuracy_meters": 5},
        "liveness": {"score": 0.98, "gesture_type": "DOUBLE_BLINK", "duration_ms": 3000},
        "client_match_score": 0.95,
        "device_info": {"os_version": "Android 14", "app_version": "1.0.0", "model": "Emulador"},
    }
    datos.update(cambios)
    return datos


def auditoria(db, event_type: str) -> list[sqlite3.Row]:
    with sqlite3.connect(db) as con:
        con.row_factory = sqlite3.Row
        return con.execute("SELECT * FROM audit_logs WHERE event_type = ?"
                           " AND (details IS NULL OR details NOT LIKE '%\"seed\": true%')", (event_type,)).fetchall()


# --- Sistema y maestros -----------------------------------------------------------------
def test_salud(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_listar_sedes(client):
    r = client.get("/api/sites")
    assert r.status_code == 200
    assert r.json()[0]["name"] == "Sede Central Sintética"


def test_crear_sede_requiere_token(client):
    r = client.post("/api/sites", json={"name": "Sede X", "latitude": -12.1, "longitude": -77.1})
    assert r.status_code == 401


def test_crear_sede_con_geocerca_por_defecto_de_50_m(client, admin):
    r = client.post("/api/sites", headers=admin,
                    json={"name": "Sede Sintética Este", "latitude": -12.0931, "longitude": -77.0365})
    assert r.status_code == 201
    assert r.json()["geofence_radius_meters"] == 50.0


@pytest.mark.parametrize("coordenadas", [{"latitude": -91, "longitude": -77}, {"latitude": -12},
                                         {"latitude": -12, "longitude": 181}])
def test_crear_sede_exige_coordenadas_wgs84_validas(client, admin, coordenadas):
    assert client.post("/api/sites", headers=admin, json={"name": "Sede Y", **coordenadas}).status_code == 422


def test_listar_trabajadores_enmascara_documento(client, admin):
    r = client.get("/api/workers", headers=admin)
    assert r.status_code == 200
    assert r.json()[0]["document_number_masked"] == "*****001"
    assert "document_number" not in r.json()[0]


def test_crear_trabajador_queda_pendiente_de_consentimiento(client, admin):
    r = client.post("/api/workers", headers=admin, json={
        "site_id": 1, "full_name": "Fabio Sintético Ríos", "document_number": "00000099",
        "email": "fabio@example.com"})
    assert r.status_code == 201
    assert r.json()["consent_status"] == "PENDING_CONSENT"
    duplicado = client.post("/api/workers", headers=admin, json={
        "full_name": "Otro", "document_number": "00000099", "email": "otro@example.com"})
    assert duplicado.status_code == 409


def test_enrolar_sin_consentimiento_es_rechazado(client, admin):
    r = client.post("/api/workers/5/biometrics", headers=admin, json={"reference_embedding": [0.1, 0.2, 0.3, 0.4]})
    assert r.status_code == 403


def test_consentir_y_enrolar(client, admin):
    r = client.post("/api/workers/5/consent", headers=admin,
                    json={"privacy_policy_version": "v1.0", "method": "OTP", "proof": "123456"})
    assert r.status_code == 201
    assert len(r.json()["consent_hash"]) == 64
    r = client.post("/api/workers/5/biometrics", headers=admin, json={"reference_embedding": [0.1, 0.2, 0.3, 0.4]})
    assert r.status_code == 200
    assert r.json()["biometric_status"] == "ENROLLED"


def test_vector_facial_se_guarda_cifrado(client, admin, db):
    client.post("/api/workers/5/consent", headers=admin,
                json={"privacy_policy_version": "v1.0", "method": "OTP", "proof": "123456"})
    client.post("/api/workers/5/biometrics", headers=admin, json={"reference_embedding": [0.1, 0.2, 0.3, 0.4]})
    with sqlite3.connect(db) as con:
        blob = con.execute("SELECT reference_embedding FROM workers WHERE id = 5").fetchone()[0]
    assert b"0.1" not in blob and len(blob) > 12


def test_revocar_consentimiento_suspende_biometria_y_deriva(client, admin, db):
    r = client.post("/api/workers/1/consent-revocation", headers=admin,
                    json={"reason": "El trabajador revoca su consentimiento"})
    assert r.status_code == 200
    assert r.json()["consent_status"] == "REVOKED"
    assert r.json()["biometric_status"] == "SUSPENDED"
    [evento] = auditoria(db, "CONSENT_REVOKED")
    assert '"alternative_channel": "ZKTECO"' in evento["details"]


# --- Sesión del supervisor (M-10, RN-012) -----------------------------------------------
@pytest.mark.parametrize("cuerpo", [
    {"supervisor_id": 1, "pin": "0000", "platform_biometric_ok": True},
    {"supervisor_id": 1, "pin": TEST_PIN, "platform_biometric_ok": False},
    {"supervisor_id": 99, "pin": TEST_PIN, "platform_biometric_ok": True},
])
def test_sesion_supervisor_rechaza_credenciales_invalidas(client, cuerpo):
    assert client.post("/api/supervisors/session", headers={"X-Device-UUID": DEVICE}, json=cuerpo).status_code == 401


def test_sesion_desde_dispositivo_no_autorizado_se_audita(client, db):
    r = client.post("/api/supervisors/session", headers={"X-Device-UUID": "dev-desconocido"},
                    json={"supervisor_id": 1, "pin": TEST_PIN, "platform_biometric_ok": True})
    assert r.status_code == 403
    assert len(auditoria(db, "DEVICE_UNAUTHORIZED")) == 1


def test_sesion_con_dispositivo_perdido_es_rechazada(client):
    r = client.post("/api/supervisors/session", headers={"X-Device-UUID": "dev-sintetico-003"},
                    json={"supervisor_id": 2, "pin": TEST_PIN, "platform_biometric_ok": True})
    assert r.status_code == 403


# --- Marcación (M-01…M-04) --------------------------------------------------------------------
def test_marcar_sin_sesion(client):
    assert client.post("/api/attendance/mark", headers={"X-Device-UUID": DEVICE}, json=marcacion()).status_code == 401


def test_marcar_desde_otro_dispositivo(client, supervisor):
    r = client.post("/api/attendance/mark", headers={**supervisor, "X-Device-UUID": "dev-sintetico-002"},
                    json=marcacion())
    assert r.status_code == 403


def test_marcar_dentro_de_geocerca(client, supervisor, db):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion())
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["status"] == "SUCCESS"
    assert cuerpo["geofence_status"] == "INSIDE_GEOFENCE"
    assert cuerpo["distance_meters"] == pytest.approx(11.12, abs=0.05)
    [evento] = auditoria(db, "SUCCESS")
    assert evento["ip_address"] and '"device_uuid": "dev-sintetico-001"' in evento["device_info"]


def test_marcar_fuera_de_geocerca_se_registra_en_rojo(client, supervisor):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(
        gps={"latitude": -12.0018, "longitude": -77.0, "accuracy_meters": 5}))
    assert r.status_code == 201
    assert r.json()["geofence_status"] == "OUTSIDE_GEOFENCE"
    assert r.json()["status"] == "OUTSIDE_GEOFENCE"


def test_gps_impreciso_requiere_aprobacion_manual_y_audita_intentos(client, supervisor, db):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(
        gps={"latitude": -12.0001, "longitude": -77.0, "accuracy_meters": 30},
        attempt_accuracies=[28, 31, 30]))
    assert r.status_code == 201
    assert r.json()["geofence_status"] == "UNCERTAIN_GEOLOCATION"
    assert r.json()["sync_status"] == "REQUIRES_MANUAL_APPROVAL"
    [evento] = auditoria(db, "UNCERTAIN_GEOLOCATION")
    assert '"attempt_count": 3' in evento["details"] and "[28.0, 31.0, 30.0]" in evento["details"]


@pytest.mark.parametrize(("cambios", "event_type"), [
    ({"gps": {"latitude": -12.0001, "longitude": -77.0, "accuracy_meters": 5, "is_mock_provider": True}},
     "FAKE_LOCATION_DETECTED"),
    ({"integrity": {"is_rooted": True}}, "ROOT_DETECTED"),
    ({"integrity": {"is_jailbroken": True}}, "JAILBREAK_DETECTED"),
    ({"liveness": {"score": 0.90, "gesture_type": "LEFT_WINK", "duration_ms": 2000}}, "LIVENESS_FAILED"),
    ({"liveness": {"score": 0.99, "gesture_type": "HEAD_TILT", "duration_ms": 5001}}, "LIVENESS_FAILED"),
    ({"client_match_score": 0.84}, "BIOMETRIC_INCONSISTENCY"),
])
def test_fraude_se_rechaza_con_422_y_queda_auditado(client, supervisor, db, cambios, event_type):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(**cambios))
    assert r.status_code == 422
    assert len(auditoria(db, event_type)) == 1
    with sqlite3.connect(db) as con:  # no se creó ninguna marcación nueva
        assert con.execute("SELECT COUNT(*) FROM attendance_events").fetchone()[0] == 6


def test_reverificacion_en_servidor_aprueba_el_mismo_rostro(client, supervisor):
    r = client.post("/api/attendance/mark", headers=supervisor,
                    json=marcacion(client_match_score=0.97, face_embedding=synthetic_embedding(1)))
    assert r.status_code == 201
    assert r.json()["server_match_score"] == pytest.approx(1.0)


def test_reverificacion_en_servidor_detecta_rostro_distinto(client, supervisor, db):
    r = client.post("/api/attendance/mark", headers=supervisor,
                    json=marcacion(client_match_score=0.97, face_embedding=synthetic_embedding(2)))
    assert r.status_code == 422
    assert "server_match_score" in auditoria(db, "BIOMETRIC_INCONSISTENCY")[0]["details"]


def test_trabajador_sin_consentimiento_no_marca_por_app(client, supervisor, db):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(worker_id=5))
    assert r.status_code == 403
    assert len(auditoria(db, "WORKER_NOT_ENROLLED")) == 1


def test_trabajador_inexistente(client, supervisor):
    assert client.post("/api/attendance/mark", headers=supervisor, json=marcacion(worker_id=99)).status_code == 404


def test_marcacion_repetida_es_idempotente(client, supervisor, db):
    datos = marcacion()
    primera = client.post("/api/attendance/mark", headers=supervisor, json=datos)
    datos["capture_timestamp"] = (datetime.fromisoformat(datos["capture_timestamp"]) - timedelta(seconds=30)).isoformat()
    segunda = client.post("/api/attendance/mark", headers=supervisor, json=datos)
    assert primera.status_code == 201 and segunda.status_code == 200
    assert segunda.json()["duplicate"] is True
    assert segunda.json()["event_id"] == primera.json()["event_id"]
    with sqlite3.connect(db) as con:
        assert con.execute("SELECT COUNT(*) FROM attendance_events").fetchone()[0] == 7


def test_marcacion_offline_de_mas_de_72_h_requiere_aprobacion(client, supervisor):
    hace_75_h = (datetime.now(UTC) - timedelta(hours=75)).isoformat()
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(capture_timestamp=hace_75_h))
    assert r.status_code == 201
    assert r.json()["sync_status"] == "REQUIRES_MANUAL_APPROVAL"


def test_marcacion_offline_de_48_h_se_sincroniza(client, supervisor):
    hace_48_h = (datetime.now(UTC) - timedelta(hours=48)).isoformat()
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(capture_timestamp=hace_48_h))
    assert r.json()["sync_status"] == "SYNCHRONIZED"


def test_hora_de_captura_en_el_futuro_no_es_confiable(client, supervisor, db):
    futuro = (datetime.now(UTC) + timedelta(minutes=5)).isoformat()
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(capture_timestamp=futuro))
    assert r.status_code == 422
    assert len(auditoria(db, "UNTRUSTWORTHY_TIME")) == 1


def test_hora_sin_zona_horaria_es_invalida(client, supervisor):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(capture_timestamp="2026-11-10T07:00:00"))
    assert r.status_code == 422


def test_aprobar_marcacion_manual(client, supervisor, admin):
    r = client.post("/api/attendance/mark", headers=supervisor, json=marcacion(
        gps={"latitude": -12.0001, "longitude": -77.0, "accuracy_meters": 40}))
    event_id = r.json()["event_id"]
    justificacion = {"reason": "Garita techada, verificado por el supervisor"}
    aprobada = client.post(f"/api/attendance/{event_id}/approve", headers=admin, json=justificacion)
    assert aprobada.status_code == 200
    assert aprobada.json()["sync_status"] == "SYNCHRONIZED"
    assert client.post(f"/api/attendance/{event_id}/approve", headers=admin, json=justificacion).status_code == 409


# --- Dashboard y auditoría (M-05, PRINCIPIO-009) ----------------------------------------------
def test_dashboard_requiere_token(client):
    assert client.get("/api/dashboard/attendance").status_code == 401


def test_dashboard_rechaza_token_expirado_o_de_otro_alcance(client, db):
    vencido = sign_token("admin", SCOPE_ADMIN, now=datetime.now(UTC) - timedelta(hours=13))
    assert client.get("/api/dashboard/attendance", headers={"Authorization": f"Bearer {vencido}"}).status_code == 401
    supervisor = sign_token("1", "supervisor")
    assert client.get("/api/dashboard/attendance",
                      headers={"Authorization": f"Bearer {supervisor}"}).status_code == 401


def test_token_no_puede_durar_mas_de_12_h(db):
    with pytest.raises(ValueError):
        sign_token("admin", SCOPE_ADMIN, ttl=timedelta(hours=13))


def test_dashboard_devuelve_pines_con_color_y_geocerca(client, admin):
    r = client.get("/api/dashboard/attendance", headers=admin)
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["total_records"] == 6
    assert (cuerpo["inside"], cuerpo["outside"], cuerpo["uncertain"]) == (4, 1, 1)
    fuera = next(d for d in cuerpo["data"] if d["geofence_status"] == "OUTSIDE_GEOFENCE")
    assert fuera["pin_color"] == "RED" and fuera["geofence_radius_meters"] == 50.0


def test_dashboard_filtra_por_trabajador_y_fecha(client, admin):
    r = client.get("/api/dashboard/attendance", headers=admin, params={"worker_id": 1})
    assert {d["worker_id"] for d in r.json()["data"]} == {1}
    desde = (datetime.now(UTC) - timedelta(hours=4)).isoformat()
    r = client.get("/api/dashboard/attendance", headers=admin, params={"start_date": desde})
    assert r.json()["total_records"] == 2


def test_listar_auditoria_por_tipo(client, admin):
    r = client.get("/api/audit-logs", headers=admin, params={"event_type": "FAKE_LOCATION_DETECTED"})
    assert r.status_code == 200
    assert [e["worker_id"] for e in r.json()] == [3]
    assert set(r.json()[0]["device_info"]) == {"device_uuid", "os_version", "app_version", "model"}


def test_auditoria_es_de_solo_insercion(db):
    with sqlite3.connect(db) as con:
        with pytest.raises(sqlite3.DatabaseError, match="solo inserción"):
            con.execute("DELETE FROM audit_logs")
        with pytest.raises(sqlite3.DatabaseError, match="solo inserción"):
            con.execute("UPDATE audit_logs SET event_type = 'SUCCESS'")
