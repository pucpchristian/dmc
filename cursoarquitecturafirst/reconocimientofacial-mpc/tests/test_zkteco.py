"""Pruebas de la recepción ADMS de relojes ZKTeco (RN-011, RN-011-A/B, RN-006, RN-018)."""
import sqlite3

SERIAL = "ZKSINT0001"


def contar(db, source: str) -> int:
    with sqlite3.connect(db) as con:
        return con.execute("SELECT COUNT(*) FROM attendance_events WHERE source = ?", (source,)).fetchone()[0]


def push(client, cuerpo: str, sn: str = SERIAL):
    return client.post("/api/adms/push", params={"SN": sn, "table": "ATTLOG"}, content=cuerpo.encode("utf-8"),
                       headers={"Content-Type": "text/plain"})


def test_push_responde_ok_y_procesa_en_segundo_plano(client, db):
    r = push(client, "5\t2026-11-10 07:30:00\t0\t1\n1\t2026-11-10 07:31:10\t0\t1\n")
    assert r.status_code == 200 and r.text == "OK"
    assert contar(db, "ZKTECO") == 2  # incluye al trabajador PENDING_CONSENT (RN-030-A)


def test_push_desduplica_en_ventana_de_60_s(client, db):
    push(client, "1\t2026-11-10 07:30:00\n1\t2026-11-10 07:30:40\n1\t2026-11-10 07:30:00\n")
    assert contar(db, "ZKTECO") == 1


def test_push_ignora_lineas_invalidas(client, db):
    push(client, "abc\t2026-11-10 07:30:00\n99\t2026-11-10 07:30:00\n1\tfecha-mala\n")
    assert contar(db, "ZKTECO") == 0


def test_reloj_no_registrado(client):
    assert push(client, "1\t2026-11-10 07:30:00\n", sn="ZKDESCONOCIDO").status_code == 403


def test_carga_mayor_a_5000_registros_responde_413(client):
    cuerpo = "".join(f"1\t2026-11-10 07:{i % 60:02d}:00\n" for i in range(5001))
    r = push(client, cuerpo)
    assert r.status_code == 413
    assert r.json()["max_records_per_request"] == 5000


def test_mas_de_10_rps_por_reloj_responde_429_con_retry_after(client):
    codigos = [push(client, "").status_code for _ in range(11)]
    assert codigos[:10] == [200] * 10
    assert codigos[10] == 429
    assert push(client, "").headers["Retry-After"] == "5"


def test_reloj_sin_latido_habilita_contingencia_movil(client, admin):
    [reloj] = client.get("/api/zkteco/devices", headers=admin).json()
    assert reloj["status"] == "BIOMETRIC_DEVICE_OFFLINE"  # los datos de prueba no tienen latido hace 30 min
    assert reloj["mobile_contingency_enabled"] is True
    push(client, "")  # un latido lo vuelve a poner en línea
    [reloj] = client.get("/api/zkteco/devices", headers=admin).json()
    assert reloj["status"] == "BIOMETRIC_DEVICE_ONLINE"
