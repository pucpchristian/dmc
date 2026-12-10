from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import catalogo, pedidos
from app.db import conectar
from scripts.crear_db import crear_db


@pytest.fixture
def db_prueba(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    ruta = crear_db(tmp_path / "prueba.db")
    monkeypatch.setenv("CAFEDMC_DB", str(ruta))
    return ruta


@pytest.fixture
def cliente(db_prueba: Path) -> TestClient:
    app = FastAPI()
    app.include_router(catalogo.router)
    app.include_router(pedidos.router)
    return TestClient(app)


def _id(ruta: Path, sql: str, valor: str) -> int:
    conn = conectar(ruta)
    try:
        return conn.execute(sql, (valor,)).fetchone()[0]
    finally:
        conn.close()


def _producto(ruta: Path, nombre: str) -> int:
    return _id(ruta, "SELECT id FROM productos WHERE nombre = ?", nombre)


def _cliente(ruta: Path, email: str) -> int:
    return _id(ruta, "SELECT id FROM clientes WHERE email = ?", email)


def _stock(c: TestClient, producto_id: int) -> int:
    return c.get(f"/productos/{producto_id}").json()["stock"]


def _nuevo_pedido(c: TestClient, ruta: Path, producto: str = "Latte", cantidad: int = 1):
    return c.post(
        "/pedidos",
        json={
            "cliente_id": _cliente(ruta, "ana@ejemplo.com"),
            "items": [{"producto_id": _producto(ruta, producto), "cantidad": cantidad}],
        },
    )


# ---------------- POST /clientes ----------------


def test_post_cliente_con_email(cliente: TestClient) -> None:
    r = cliente.post("/clientes", json={"nombre": "Rosa", "email": "rosa@ejemplo.com"})
    assert r.status_code == 201
    assert r.json()["email"] == "rosa@ejemplo.com"


def test_post_cliente_sin_email(cliente: TestClient) -> None:
    r1 = cliente.post("/clientes", json={"nombre": "Sin correo 1", "email": ""})
    r2 = cliente.post("/clientes", json={"nombre": "Sin correo 2"})
    assert r1.status_code == r2.status_code == 201
    assert r1.json()["email"] is None


def test_post_cliente_email_duplicado(cliente: TestClient) -> None:
    r = cliente.post("/clientes", json={"nombre": "Otra Ana", "email": "ANA@ejemplo.com"})
    assert r.status_code == 409


def test_post_cliente_email_invalido(cliente: TestClient) -> None:
    assert cliente.post("/clientes", json={"nombre": "X", "email": "malo"}).status_code == 422


# ---------------- GET /clientes ----------------


def test_get_clientes_por_email(cliente: TestClient) -> None:
    r = cliente.get("/clientes", params={"email": "Luis@Ejemplo.com"})
    assert r.status_code == 200
    assert [c["nombre"] for c in r.json()] == ["Luis Ríos"]
    assert cliente.get("/clientes", params={"email": "nadie@x.com"}).json() == []


# ---------------- POST /pedidos ----------------


def test_post_pedido_calcula_total_y_descuenta_stock(cliente: TestClient, db_prueba: Path):
    latte = _producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    r = _nuevo_pedido(cliente, db_prueba, "Latte", 2)
    assert r.status_code == 201
    pedido = r.json()
    assert pedido["estado"] == "pendiente"
    assert pedido["total"] == 2200
    assert pedido["items"][0]["subtotal"] == 2200
    assert _stock(cliente, latte) == antes - 2


def test_post_pedido_sin_stock_no_guarda_nada(cliente: TestClient, db_prueba: Path):
    latte = _producto(db_prueba, "Latte")
    torta = _producto(db_prueba, "Torta de chocolate")
    antes_latte = _stock(cliente, latte)
    total_pedidos = len(cliente.get("/pedidos").json())
    r = cliente.post(
        "/pedidos",
        json={
            "cliente_id": _cliente(db_prueba, "ana@ejemplo.com"),
            "items": [
                {"producto_id": latte, "cantidad": 1},
                {"producto_id": torta, "cantidad": 99},
            ],
        },
    )
    assert r.status_code == 409
    assert _stock(cliente, latte) == antes_latte  # se deshizo el descuento del Latte
    assert len(cliente.get("/pedidos").json()) == total_pedidos


def test_post_pedido_cliente_inexistente(cliente: TestClient, db_prueba: Path):
    r = cliente.post(
        "/pedidos",
        json={"cliente_id": 9999, "items": [{"producto_id": 1, "cantidad": 1}]},
    )
    assert r.status_code == 404


def test_post_pedido_producto_inexistente(cliente: TestClient, db_prueba: Path):
    r = cliente.post(
        "/pedidos",
        json={
            "cliente_id": _cliente(db_prueba, "ana@ejemplo.com"),
            "items": [{"producto_id": 9999, "cantidad": 1}],
        },
    )
    assert r.status_code == 404


# ---------------- GET /pedidos y /pedidos/{id} ----------------


def test_get_pedidos_filtra_por_estado(cliente: TestClient) -> None:
    r = cliente.get("/pedidos", params={"estado": "entregado"})
    assert r.status_code == 200
    assert len(r.json()) == 2
    assert {p["estado"] for p in r.json()} == {"entregado"}


@pytest.mark.parametrize("estado", ["en_preparacion", "listo", "cancelado", "inventado"])
def test_get_pedidos_estado_invalido(cliente: TestClient, estado: str) -> None:
    assert cliente.get("/pedidos", params={"estado": estado}).status_code == 422


def test_get_pedido(cliente: TestClient, db_prueba: Path) -> None:
    pid = _nuevo_pedido(cliente, db_prueba).json()["id"]
    r = cliente.get(f"/pedidos/{pid}")
    assert r.status_code == 200
    assert r.json()["items"][0]["nombre"] == "Latte"


def test_get_pedido_inexistente(cliente: TestClient) -> None:
    assert cliente.get("/pedidos/9999").status_code == 404


# ---------------- PATCH /pedidos/{id}/estado ----------------

# Especificación escrita a mano (no se deriva del código, para poder detectar errores en él).
ESTADOS = ["pendiente", "pagado", "entregado", "anulado"]
VALIDAS = [
    ("pendiente", "pagado"),
    ("pagado", "entregado"),
    ("pendiente", "anulado"),
    ("pagado", "anulado"),
]
INVALIDAS = [(a, n) for a in ESTADOS for n in ESTADOS if (a, n) not in VALIDAS]  # 12 casos
CAMINO = {  # cómo llegar a cada estado desde 'pendiente'
    "pendiente": [],
    "pagado": ["pagado"],
    "entregado": ["pagado", "entregado"],
    "anulado": ["anulado"],
}


def _pedido_en(c: TestClient, ruta: Path, estado: str) -> int:
    pid = _nuevo_pedido(c, ruta).json()["id"]
    for paso in CAMINO[estado]:
        assert c.patch(f"/pedidos/{pid}/estado", json={"estado": paso}).status_code == 200
    return pid


@pytest.mark.parametrize(("actual", "nuevo"), VALIDAS)
def test_transicion_valida(cliente: TestClient, db_prueba: Path, actual, nuevo) -> None:
    pid = _pedido_en(cliente, db_prueba, actual)
    r = cliente.patch(f"/pedidos/{pid}/estado", json={"estado": nuevo})
    assert r.status_code == 200
    assert r.json()["estado"] == nuevo


@pytest.mark.parametrize(("actual", "nuevo"), INVALIDAS)
def test_transicion_invalida(cliente: TestClient, db_prueba: Path, actual, nuevo) -> None:
    pid = _pedido_en(cliente, db_prueba, actual)
    r = cliente.patch(f"/pedidos/{pid}/estado", json={"estado": nuevo})
    assert r.status_code == 409
    assert cliente.get(f"/pedidos/{pid}").json()["estado"] == actual  # no cambió


@pytest.mark.parametrize("previo", ["pendiente", "pagado"])
def test_anular_devuelve_stock(cliente: TestClient, db_prueba: Path, previo: str) -> None:
    latte = _producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    pid = _nuevo_pedido(cliente, db_prueba, "Latte", 3).json()["id"]
    for paso in CAMINO[previo]:
        cliente.patch(f"/pedidos/{pid}/estado", json={"estado": paso})
    assert _stock(cliente, latte) == antes - 3
    r = cliente.patch(f"/pedidos/{pid}/estado", json={"estado": "anulado"})
    assert r.status_code == 200
    assert _stock(cliente, latte) == antes


def test_transicion_rechazada_no_devuelve_stock(cliente: TestClient, db_prueba: Path) -> None:
    latte = _producto(db_prueba, "Latte")
    pid = _pedido_en(cliente, db_prueba, "entregado")
    antes = _stock(cliente, latte)
    assert cliente.patch(f"/pedidos/{pid}/estado", json={"estado": "anulado"}).status_code == 409
    assert _stock(cliente, latte) == antes


@pytest.mark.parametrize("viejo", ["en_preparacion", "listo", "cancelado"])
def test_estados_anteriores_ya_no_existen(cliente: TestClient, db_prueba: Path, viejo) -> None:
    pid = _nuevo_pedido(cliente, db_prueba).json()["id"]
    assert cliente.patch(f"/pedidos/{pid}/estado", json={"estado": viejo}).status_code == 422


def test_patch_estado_pedido_inexistente(cliente: TestClient) -> None:
    r = cliente.patch("/pedidos/9999/estado", json={"estado": "pagado"})
    assert r.status_code == 404


# ---------------- GET /reportes/mas-vendidos ----------------


def test_get_mas_vendidos_excluye_anulados(cliente: TestClient) -> None:
    r = cliente.get("/reportes/mas-vendidos", params={"limite": 3})
    assert r.status_code == 200
    ranking = r.json()
    assert ranking[0] == {
        "producto_id": ranking[0]["producto_id"], "nombre": "Espresso", "cantidad_vendida": 3,
    }
    assert "Limonada" not in {p["nombre"] for p in ranking}  # su pedido está anulado


def test_get_mas_vendidos_limite_invalido(cliente: TestClient) -> None:
    assert cliente.get("/reportes/mas-vendidos", params={"limite": 0}).status_code == 422
