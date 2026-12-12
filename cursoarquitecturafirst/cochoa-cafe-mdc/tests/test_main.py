from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.catalogo_main import app as catalogo_app
from app.main import app
from scripts.crear_db import crear_db


@pytest.fixture
def cliente(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CAFEDMC_DB", str(crear_db(tmp_path / "prueba.db")))
    return TestClient(app)


def test_servicio_pedidos_monta_sus_rutas_y_no_las_del_catalogo() -> None:
    rutas = set(app.openapi()["paths"])
    assert {
        "/clientes",
        "/clientes/{cliente_id}",
        "/clientes/{cliente_id}/pedidos",
        "/pedidos",
        "/pedidos/{pedido_id}",
        "/pedidos/{pedido_id}/estado",
        "/reportes/mas-vendidos",
    } <= rutas
    assert not {"/productos", "/categorias", "/stock/descontar"} & rutas


def test_servicio_catalogo_monta_menu_y_stock_y_no_pedidos() -> None:
    rutas = set(catalogo_app.openapi()["paths"])
    assert {
        "/categorias", "/productos", "/productos/{producto_id}",
        "/stock/descontar", "/stock/reponer",
    } <= rutas
    assert not {"/pedidos", "/clientes"} & rutas


def test_openapi_disponible(cliente: TestClient) -> None:
    r = cliente.get("/openapi.json")
    assert r.status_code == 200
    assert r.json()["info"]["title"] == "CaféDMC"


@pytest.mark.parametrize("servicio", [app, catalogo_app])
def test_sin_base_responde_503_con_instrucciones(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, servicio
) -> None:
    monkeypatch.setenv("CAFEDMC_DB", str(tmp_path / "no_existe.db"))
    ruta = "/pedidos" if servicio is app else "/productos"
    r = TestClient(servicio).get(ruta)
    assert r.status_code == 503
    assert "crear_db.py" in r.json()["detail"]


def test_app_responde_de_punta_a_punta(cliente: TestClient) -> None:
    assert cliente.get("/pedidos").status_code == 200
    assert cliente.get("/reportes/mas-vendidos").status_code == 200
