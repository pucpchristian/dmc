"""Pruebas de punta a punta de la API completa (app.main), por historia de usuario.

Las pruebas detalladas de cada endpoint están en test_catalogo.py y test_pedidos.py;
aquí se recorre cada historia como lo haría un usuario, solo por HTTP.
"""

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


def _productos(api: TestClient) -> dict[str, dict]:
    return {p["nombre"]: p for p in catalogo().get("/productos").json()}


def _registrar_cliente(api: TestClient, nombre: str = "Rosa", email: str | None = None) -> int:
    r = api.post("/clientes", json={"nombre": nombre, "email": email})
    assert r.status_code == 201
    return r.json()["id"]


def _pedir(api: TestClient, cliente_id: int, items: dict[str, int]):
    productos = _productos(api)
    return api.post(
        "/pedidos",
        json={
            "cliente_id": cliente_id,
            "items": [
                {"producto_id": productos[n]["id"], "cantidad": c} for n, c in items.items()
            ],
        },
    )


def _cambiar(api: TestClient, pedido_id: int, estado: str):
    return api.patch(f"/pedidos/{pedido_id}/estado", json={"estado": estado})


# ------------------------------------------------------------------
# Historia 1: Como cliente, quiero ver los productos por categoría
#             con precio y stock.
# ------------------------------------------------------------------


def test_h1_cliente_ve_productos_por_categoria_con_precio_y_stock(api: TestClient) -> None:
    categorias = catalogo().get("/categorias").json()
    assert len(categorias) == 3

    for categoria in categorias:
        r = catalogo().get("/productos", params={"categoria_id": categoria["id"]})
        assert r.status_code == 200
        productos = r.json()
        assert productos, f"La categoría {categoria['nombre']} no tiene productos"
        for p in productos:
            assert p["categoria"] == categoria["nombre"]
            assert p["precio"] > 0
            assert p["stock"] >= 0


# ------------------------------------------------------------------
# Historia 2: Como cliente, quiero hacer un pedido con varios
#             productos y cantidades.
# ------------------------------------------------------------------


def test_h2_cliente_hace_pedido_con_varios_productos(api: TestClient) -> None:
    cliente_id = _registrar_cliente(api, "Rosa", "rosa@ejemplo.com")

    r = _pedir(api, cliente_id, {"Capuchino": 2, "Croissant": 3, "Limonada": 1})

    assert r.status_code == 201
    pedido = r.json()
    assert pedido["cliente_id"] == cliente_id
    assert pedido["estado"] == "pendiente"
    assert {i["nombre"]: i["cantidad"] for i in pedido["items"]} == {
        "Capuchino": 2, "Croissant": 3, "Limonada": 1,
    }
    assert api.get(f"/pedidos/{pedido['id']}").json() == pedido


def test_h2_cliente_sin_email_tambien_puede_pedir(api: TestClient) -> None:
    cliente_id = _registrar_cliente(api, "Cliente de mostrador")
    assert _pedir(api, cliente_id, {"Espresso": 1}).status_code == 201


# ------------------------------------------------------------------
# Historia 3: Como cajero, quiero que el sistema rechace pedidos sin
#             stock y calcule el total.
# ------------------------------------------------------------------


def test_h3_sistema_calcula_total_y_descuenta_stock(api: TestClient) -> None:
    antes = _productos(api)
    cliente_id = _registrar_cliente(api)

    pedido = _pedir(api, cliente_id, {"Latte": 2, "Torta de chocolate": 1}).json()

    # Latte 1100 x 2 + Torta 1200 x 1 = 3400 céntimos (S/ 34.00)
    assert pedido["total"] == 3400
    assert sum(i["subtotal"] for i in pedido["items"]) == pedido["total"]
    despues = _productos(api)
    assert despues["Latte"]["stock"] == antes["Latte"]["stock"] - 2
    assert despues["Torta de chocolate"]["stock"] == antes["Torta de chocolate"]["stock"] - 1


def test_h3_sistema_rechaza_pedido_sin_stock_y_no_guarda_nada(api: TestClient) -> None:
    antes = _productos(api)
    pedidos_antes = len(api.get("/pedidos").json())
    cliente_id = _registrar_cliente(api)
    sin_stock = antes["Torta de chocolate"]["stock"] + 1

    r = _pedir(api, cliente_id, {"Latte": 1, "Torta de chocolate": sin_stock})

    assert r.status_code == 409
    assert "Stock insuficiente" in r.json()["detail"]
    assert _productos(api) == antes  # ni el Latte se descontó
    assert len(api.get("/pedidos").json()) == pedidos_antes


def test_h3_se_puede_vender_exactamente_el_stock_disponible(api: TestClient) -> None:
    stock = _productos(api)["Torta de chocolate"]["stock"]
    cliente_id = _registrar_cliente(api)

    assert _pedir(api, cliente_id, {"Torta de chocolate": stock}).status_code == 201
    assert _productos(api)["Torta de chocolate"]["stock"] == 0
    assert _pedir(api, cliente_id, {"Torta de chocolate": 1}).status_code == 409


# ------------------------------------------------------------------
# Historia 4: Como administrador, quiero saber qué productos se
#             venden más.
# ------------------------------------------------------------------


def test_h4_ranking_se_actualiza_con_nuevas_ventas(api: TestClient) -> None:
    cliente_id = _registrar_cliente(api)
    _pedir(api, cliente_id, {"Frappé de vainilla": 10})

    ranking = api.get("/reportes/mas-vendidos").json()

    assert ranking[0]["nombre"] == "Frappé de vainilla"
    assert ranking[0]["cantidad_vendida"] == 10
    cantidades = [p["cantidad_vendida"] for p in ranking]
    assert cantidades == sorted(cantidades, reverse=True)


def test_h4_pedidos_anulados_no_cuentan_en_el_ranking(api: TestClient) -> None:
    cliente_id = _registrar_cliente(api)
    pedido_id = _pedir(api, cliente_id, {"Frappé de vainilla": 10}).json()["id"]
    assert _cambiar(api, pedido_id, "anulado").status_code == 200

    nombres = {p["nombre"] for p in api.get("/reportes/mas-vendidos").json()}

    assert "Frappé de vainilla" not in nombres


# ------------------------------------------------------------------
# Ciclo de vida completo de un pedido
# ------------------------------------------------------------------


def test_ciclo_completo_hasta_entregado(api: TestClient) -> None:
    cliente_id = _registrar_cliente(api)
    pedido_id = _pedir(api, cliente_id, {"Americano": 1}).json()["id"]

    for estado in ["pagado", "entregado"]:
        r = _cambiar(api, pedido_id, estado)
        assert r.status_code == 200
        assert r.json()["estado"] == estado

    assert _cambiar(api, pedido_id, "anulado").status_code == 409
    entregados = api.get("/pedidos", params={"estado": "entregado"}).json()
    assert pedido_id in {p["id"] for p in entregados}


def test_anular_pedido_pagado_devuelve_stock(api: TestClient) -> None:
    antes = _productos(api)["Capuchino"]["stock"]
    cliente_id = _registrar_cliente(api)
    pedido_id = _pedir(api, cliente_id, {"Capuchino": 4}).json()["id"]
    _cambiar(api, pedido_id, "pagado")

    assert _cambiar(api, pedido_id, "anulado").status_code == 200
    assert _productos(api)["Capuchino"]["stock"] == antes
