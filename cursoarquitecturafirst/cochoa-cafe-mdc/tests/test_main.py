from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from scripts.crear_db import crear_db


@pytest.fixture
def cliente(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CAFEDMC_DB", str(crear_db(tmp_path / "prueba.db")))
    return TestClient(app)


def test_app_monta_los_routers_de_ambos_contextos() -> None:
    rutas = set(app.openapi()["paths"])
    assert {
        "/categorias",
        "/productos",
        "/productos/{producto_id}",
        "/clientes",
        "/pedidos",
        "/pedidos/{pedido_id}",
        "/pedidos/{pedido_id}/estado",
        "/reportes/mas-vendidos",
    } <= rutas


def test_openapi_disponible(cliente: TestClient) -> None:
    r = cliente.get("/openapi.json")
    assert r.status_code == 200
    assert r.json()["info"]["title"] == "CaféDMC"


def test_sin_base_responde_503_con_instrucciones(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CAFEDMC_DB", str(tmp_path / "no_existe.db"))
    r = TestClient(app).get("/productos")
    assert r.status_code == 503
    assert "crear_db.py" in r.json()["detail"]


def test_app_responde_de_punta_a_punta(cliente: TestClient) -> None:
    assert cliente.get("/productos").status_code == 200
    assert cliente.get("/reportes/mas-vendidos").status_code == 200
