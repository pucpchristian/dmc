"""Fixtures compartidas. Usan una base temporal con datos sintéticos (RN-015): nunca data/asistencia.db."""
import pytest
from fastapi.testclient import TestClient

from app import zkteco
from app.main import app
from app.security import SCOPE_ADMIN, sign_token
from scripts.create_db import create

TEST_PIN = "4321"  # PIN sintético solo para la base temporal de pruebas
DEVICE = "dev-sintetico-001"


@pytest.fixture()
def db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("FACIAL_DB", str(path))
    monkeypatch.setenv("FACIAL_TOKEN_SECRET", "secreto-solo-para-pruebas")
    zkteco.reset_rate_limits()
    create(path, supervisor_pin=TEST_PIN)
    return path


@pytest.fixture()
def client(db):
    return TestClient(app)


@pytest.fixture()
def admin(db):
    return {"Authorization": f"Bearer {sign_token('admin-pruebas', SCOPE_ADMIN)}"}


@pytest.fixture()
def supervisor(client):
    """Cabeceras de un supervisor autenticado con PIN + biometría desde su dispositivo primario."""
    r = client.post("/api/supervisors/session", headers={"X-Device-UUID": DEVICE},
                    json={"supervisor_id": 1, "pin": TEST_PIN, "platform_biometric_ok": True})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['session_token']}", "X-Device-UUID": DEVICE}
