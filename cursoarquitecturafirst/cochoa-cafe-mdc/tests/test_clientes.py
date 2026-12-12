from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from scripts.crear_db import crear_db
from tests.conftest import catalogo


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


# ---------------- GET /clientes/{id}/pedidos ----------------


def _id_por_email(api: TestClient, email: str) -> int:
    return api.get("/clientes", params={"email": email}).json()[0]["id"]


def test_get_pedidos_de_cliente_devuelve_solo_los_suyos(api: TestClient) -> None:
    ana = _id_por_email(api, "ana@ejemplo.com")  # tiene 2 pedidos en los datos de prueba

    r = api.get(f"/clientes/{ana}/pedidos")

    assert r.status_code == 200
    pedidos = r.json()
    assert len(pedidos) == 2
    assert {p["cliente_id"] for p in pedidos} == {ana}
    assert all(p["items"] for p in pedidos)


def test_get_pedidos_de_cliente_mas_recientes_primero(api: TestClient) -> None:
    ana = _id_por_email(api, "ana@ejemplo.com")
    latte_id = next(p["id"] for p in catalogo().get("/productos").json() if p["nombre"] == "Latte")
    nuevo = api.post(
        "/pedidos", json={"cliente_id": ana, "items": [{"producto_id": latte_id, "cantidad": 1}]}
    ).json()

    ids = [p["id"] for p in api.get(f"/clientes/{ana}/pedidos").json()]

    assert ids[0] == nuevo["id"]
    assert ids == sorted(ids, reverse=True)


def test_get_pedidos_de_cliente_sin_pedidos_devuelve_lista_vacia(api: TestClient) -> None:
    nuevo = api.post("/clientes", json={"nombre": "Sin pedidos"}).json()

    r = api.get(f"/clientes/{nuevo['id']}/pedidos")

    assert r.status_code == 200
    assert r.json() == []


def test_get_pedidos_de_cliente_inexistente_devuelve_404(api: TestClient) -> None:
    r = api.get("/clientes/9999/pedidos")

    assert r.status_code == 404
    assert r.json()["detail"] == "El cliente 9999 no existe"
