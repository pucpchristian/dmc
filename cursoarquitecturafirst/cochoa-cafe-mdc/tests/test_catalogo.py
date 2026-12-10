from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import catalogo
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
    return TestClient(app)


def _id_producto(ruta: Path, nombre: str) -> int:
    conn = conectar(ruta)
    try:
        return conn.execute("SELECT id FROM productos WHERE nombre = ?", (nombre,)).fetchone()[0]
    finally:
        conn.close()


# ---------------- Endpoints ----------------


def test_get_categorias(cliente: TestClient) -> None:
    r = cliente.get("/categorias")
    assert r.status_code == 200
    assert {c["nombre"] for c in r.json()} == {"Café", "Bebidas frías", "Pastelería"}


def test_get_productos_lista_todos_con_precio_y_stock(cliente: TestClient) -> None:
    r = cliente.get("/productos")
    assert r.status_code == 200
    productos = r.json()
    assert len(productos) == 8
    assert {"categoria", "precio", "stock"} <= productos[0].keys()


def test_get_productos_filtra_por_categoria(cliente: TestClient) -> None:
    cafe = next(c for c in cliente.get("/categorias").json() if c["nombre"] == "Café")
    r = cliente.get("/productos", params={"categoria_id": cafe["id"]})
    assert r.status_code == 200
    assert {p["categoria"] for p in r.json()} == {"Café"}
    assert len(r.json()) == 4


def test_get_productos_categoria_invalida(cliente: TestClient) -> None:
    assert cliente.get("/productos", params={"categoria_id": 0}).status_code == 422


def test_get_producto(cliente: TestClient, db_prueba: Path) -> None:
    pid = _id_producto(db_prueba, "Latte")
    r = cliente.get(f"/productos/{pid}")
    assert r.status_code == 200
    assert r.json()["precio"] == 1100


def test_get_producto_inexistente(cliente: TestClient) -> None:
    assert cliente.get("/productos/9999").status_code == 404


def test_productos_inactivos_no_se_listan(cliente: TestClient, db_prueba: Path) -> None:
    conn = conectar(db_prueba)
    with conn:
        conn.execute("UPDATE productos SET activo = 0 WHERE nombre = ?", ("Limonada",))
    conn.close()
    nombres = {p["nombre"] for p in cliente.get("/productos").json()}
    assert "Limonada" not in nombres


# ---------------- Servicio de stock ----------------


def test_descontar_stock_devuelve_precios_y_descuenta(db_prueba: Path) -> None:
    pid = _id_producto(db_prueba, "Latte")
    conn = conectar(db_prueba)
    try:
        antes = catalogo.obtener_producto(conn, pid).stock
        precios = catalogo.descontar_stock(conn, [(pid, 2)])
        assert precios == {pid: 1100}
        assert catalogo.obtener_producto(conn, pid).stock == antes - 2
    finally:
        conn.close()


def test_descontar_stock_insuficiente(db_prueba: Path) -> None:
    pid = _id_producto(db_prueba, "Torta de chocolate")
    conn = conectar(db_prueba)
    try:
        with pytest.raises(catalogo.StockInsuficiente):
            catalogo.descontar_stock(conn, [(pid, 1000)])
    finally:
        conn.close()


def test_descontar_stock_producto_inactivo(db_prueba: Path) -> None:
    pid = _id_producto(db_prueba, "Limonada")
    conn = conectar(db_prueba)
    try:
        conn.execute("UPDATE productos SET activo = 0 WHERE id = ?", (pid,))
        with pytest.raises(catalogo.ProductoInactivo):
            catalogo.descontar_stock(conn, [(pid, 1)])
    finally:
        conn.close()


def test_descontar_stock_producto_inexistente(db_prueba: Path) -> None:
    conn = conectar(db_prueba)
    try:
        with pytest.raises(catalogo.ProductoNoEncontrado):
            catalogo.descontar_stock(conn, [(9999, 1)])
    finally:
        conn.close()


def test_reponer_stock(db_prueba: Path) -> None:
    pid = _id_producto(db_prueba, "Croissant")
    conn = conectar(db_prueba)
    try:
        antes = catalogo.obtener_producto(conn, pid).stock
        catalogo.reponer_stock(conn, [(pid, 3)])
        assert catalogo.obtener_producto(conn, pid).stock == antes + 3
    finally:
        conn.close()
