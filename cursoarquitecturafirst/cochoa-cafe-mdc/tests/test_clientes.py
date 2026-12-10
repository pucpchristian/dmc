from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from scripts.crear_db import crear_db


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CAFEDMC_DB", str(crear_db(tmp_path / "prueba.db")))
    return TestClient(app)


def test_get_cliente_devuelve_solo_id_nombre_y_email(api: TestClient) -> None:
    creado = api.post("/clientes", json={"nombre": "Rosa", "email": "rosa@ejemplo.com"}).json()

    r = api.get(f"/clientes/{creado['id']}")

    assert r.status_code == 200
    assert r.json() == {"id": creado["id"], "nombre": "Rosa", "email": "rosa@ejemplo.com"}


def test_get_cliente_sin_email(api: TestClient) -> None:
    creado = api.post("/clientes", json={"nombre": "Mostrador"}).json()

    r = api.get(f"/clientes/{creado['id']}")

    assert r.status_code == 200
    assert r.json()["email"] is None


def test_get_cliente_inexistente_devuelve_404(api: TestClient) -> None:
    r = api.get("/clientes/9999")

    assert r.status_code == 404
    assert r.json()["detail"] == "El cliente 9999 no existe"


def test_get_cliente_id_no_numerico_devuelve_422(api: TestClient) -> None:
    assert api.get("/clientes/abc").status_code == 422
