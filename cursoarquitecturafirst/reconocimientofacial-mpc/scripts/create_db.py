"""Crea data/asistencia.db desde db/schema.sql y carga datos 100 % sintéticos (RN-015, PRINCIPIO-008).

Uso:  poetry run python scripts/create_db.py          (crea si no existe)
      poetry run python scripts/create_db.py --reset  (borra y vuelve a crear)

El PIN del supervisor de demostración se genera al azar y se muestra una sola vez en
pantalla: no queda escrito en el código (PRINCIPIO-007).
"""
import json
import math
import random
import secrets
import sqlite3
import sys
import uuid
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # permite ejecutar el script directamente

from app import biometrics, clock, geofence
from app.audit import record_event
from app.db import connect, db_path
from app.security import consent_hash, hash_pin

SCHEMA = ROOT / "db" / "schema.sql"
EMBEDDING_DIMENSIONS = 8

TENANT = ("Seguridad Sintética S.A.C.", "20000000001")
SITES = [  # (nombre, latitud, longitud, tiene ZKTeco) — coordenadas sintéticas
    ("Sede Central Sintética", -12.000000, -77.000000, True),
    ("Garita Norte Sintética", -12.010000, -77.010000, False),
    ("Almacén Sur Sintético", -12.050000, -76.990000, False),
]
WORKERS = [  # (nombre, DNI, correo, sede, consiente, enrolado)
    ("Ana Sintética Ruiz", "00000001", "ana@example.com", 1, True, True),
    ("Bruno Prueba Díaz", "00000002", "bruno@example.com", 2, True, True),
    ("Carla Ficticia León", "00000003", "carla@example.com", 1, True, True),
    ("Diego Demo Paz", "00000004", "diego@example.com", 3, True, False),
    ("Elena Mock Soto", "00000005", "elena@example.com", 1, False, False),
]
SUPERVISORS = [  # (nombre, correo, dispositivo primario, respaldo, estado)
    ("Supervisor Sintético Uno", "sup1@example.com", "dev-sintetico-001", "dev-sintetico-002", "AUTHORIZED"),
    ("Supervisor Sintético Dos", "sup2@example.com", "dev-sintetico-003", None, "LOST_OR_DESTROYED"),
]
ZKTECO = [("ZKSINT0001", 1, timedelta(minutes=30))]  # sin latido hace 30 min → contingencia (RN-018)
ATTENDANCE = [  # (trabajador, sede, metros al norte, metros al este, precisión GPS, hace cuántas horas)
    (1, 1, 12, 0, 6, 2),
    (3, 1, 20, 28, 8, 3),
    (2, 2, 0, 130, 7, 5),
    (1, 1, -15, 10, 5, 26),
    (2, 2, 10, 5, 40, 27),
    (3, 1, 0, -45, 9, 30),
]
FRAUD = [  # (trabajador, tipo de evento, detalle)
    (3, "FAKE_LOCATION_DETECTED", {"declared_coordinates": "-12.300000,-77.300000"}),
    (1, "LIVENESS_FAILED", {"score": 0.81, "gesture_type": "DOUBLE_BLINK", "duration_ms": 6200}),
]
DEVICE_INFO = {"device_uuid": "dev-sintetico-001", "os_version": "Android 14", "app_version": "1.0.0",
               "model": "Emulador sintético"}


def synthetic_embedding(seed: int) -> list[float]:
    rng = random.Random(seed)
    return [round(rng.uniform(-1, 1), 4) for _ in range(EMBEDDING_DIMENSIONS)]


def offset(lat: float, lon: float, north_m: float, east_m: float) -> tuple[float, float]:
    """Desplaza una coordenada unos metros (aproximación local, suficiente para datos de prueba)."""
    return (round(lat + north_m / 111_320, 6),
            round(lon + east_m / (111_320 * math.cos(math.radians(lat))), 6))


def _seed(con: sqlite3.Connection, supervisor_pin: str) -> None:
    now = clock.utc_now()
    now_iso = clock.to_iso(now)
    cur = con.cursor()
    cur.execute("INSERT INTO tenants(name, ruc, salt) VALUES (?,?,?)", (*TENANT, secrets.token_hex(16)))
    cur.executemany("INSERT INTO sites(tenant_id, name, latitude, longitude, has_zkteco) VALUES (1,?,?,?,?)",
                    [(n, la, lo, int(z)) for n, la, lo, z in SITES])
    for index, (name, dni, email, site, consents, enrolled) in enumerate(WORKERS, start=1):
        cur.execute("INSERT INTO workers(tenant_id, site_id, full_name, document_number, email) VALUES (1,?,?,?,?)",
                    (site, name, dni, email))
        if consents:
            cur.execute("INSERT INTO consents(worker_id, privacy_policy_version, method, consent_timestamp,"
                        " consent_hash) VALUES (?, 'v1.0', 'OTP', ?, ?)",
                        (index, now_iso, consent_hash("v1.0", index, now_iso)))
            cur.execute("UPDATE workers SET consent_status = 'CONSENTED' WHERE id = ?", (index,))
        if enrolled:
            key = biometrics.new_key()
            cur.execute("INSERT INTO encryption_keys(worker_id, key_material, created_at) VALUES (?,?,?)",
                        (index, key, now_iso))
            cur.execute("UPDATE workers SET biometric_status = 'ENROLLED', reference_embedding = ? WHERE id = ?",
                        (biometrics.encrypt_embedding(key, synthetic_embedding(index)), index))
    for name, email, primary, backup, status in SUPERVISORS:
        salt = secrets.token_hex(16)
        cur.execute("INSERT INTO supervisors(tenant_id, full_name, email, pin_salt, pin_hash) VALUES (1,?,?,?,?)",
                    (name, email, salt, hash_pin(supervisor_pin, salt)))
        cur.execute("INSERT INTO devices(supervisor_id, primary_device_uuid, backup_device_uuid, status)"
                    " VALUES (?,?,?,?)", (cur.lastrowid, primary, backup, status))
    for serial, site, silence in ZKTECO:
        cur.execute("INSERT INTO zkteco_devices VALUES (?,?,?)", (serial, site, clock.to_iso(now - silence)))

    sites = {i: (la, lo) for i, (_, la, lo, _) in enumerate(SITES, start=1)}
    for worker, site, north, east, accuracy, hours in ATTENDANCE:
        lat, lon = offset(*sites[site], north, east)
        distance = round(geofence.haversine_m(*sites[site], lat, lon), 2)
        status = geofence.evaluate(distance, 50.0, accuracy)
        sync = "REQUIRES_MANUAL_APPROVAL" if status == geofence.UNCERTAIN else "SYNCHRONIZED"
        moment = clock.to_iso(now - timedelta(hours=hours))
        event_id = str(uuid.uuid4())
        cur.execute(
            "INSERT INTO attendance_events(id, tenant_id, worker_id, site_id, source, device_uuid, capture_timestamp,"
            " ntp_timestamp, gps_latitude, gps_longitude, gps_accuracy_meters, distance_meters, geofence_status,"
            " sync_status, liveness_score, client_match_score, attempt_count)"
            " VALUES (?, 1, ?, ?, 'MOBILE', 'dev-sintetico-001', ?, ?, ?, ?, ?, ?, ?, ?, 0.98, 0.95, 1)",
            (event_id, worker, site, moment, moment, lat, lon, accuracy, distance, status, sync))
        event_type = {geofence.INSIDE: "SUCCESS", geofence.OUTSIDE: "OUTSIDE_GEOFENCE",
                      geofence.UNCERTAIN: "UNCERTAIN_GEOLOCATION"}[status]
        record_event(con, tenant_id=1, worker_id=worker, event_type=event_type, gps_coordinates=f"{lat:.6f},{lon:.6f}",
                     geofence_status=status, ip_address="10.0.0.10", device_info=DEVICE_INFO,
                     details={"attendance_event_id": event_id, "distance_meters": distance, "seed": True})
    for worker, event_type, details in FRAUD:
        record_event(con, tenant_id=1, worker_id=worker, event_type=event_type, ip_address="10.0.0.10",
                     device_info=DEVICE_INFO, details={**details, "seed": True})


def create(db: Path | None = None, reset: bool = False, supervisor_pin: str | None = None) -> Path:
    db = db or db_path()
    db.parent.mkdir(parents=True, exist_ok=True)
    if reset and db.exists():
        db.unlink()
    new = not db.exists()
    con = connect(db)
    try:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        if new:
            pin = supervisor_pin or f"{secrets.randbelow(10**4):04d}"
            with con:
                _seed(con, pin)
            if supervisor_pin is None:
                print(f"PIN de los supervisores de demostración: {pin} (anótalo; no se vuelve a mostrar)")
    finally:
        con.close()
    return db


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # consolas de Windows (cp1252)
    ruta = create(reset="--reset" in sys.argv)
    con = sqlite3.connect(ruta)
    for tabla in ["tenants", "sites", "workers", "consents", "supervisors", "devices", "zkteco_devices",
                  "attendance_events", "audit_logs"]:
        n = con.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]  # nombres de una lista fija
        print(f"{tabla:<18} {n:>3} filas")
    con.close()
    print(f"Base lista en {ruta}")
    print("   Vector facial de referencia de prueba (trabajador 1):", json.dumps(synthetic_embedding(1)))
