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
    app.include_router(catalogo.router_stock)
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


# ---------------- API interna de stock (la usa el servicio Pedidos) ----------------


def _stock(c: TestClient, pid: int) -> int:
    return c.get(f"/productos/{pid}").json()["stock"]


def _mov(c: TestClient, ruta: str, items: list[tuple[int, int]], clave: str | None = "k1"):
    cabeceras = {"Idempotency-Key": clave} if clave else {}
    cuerpo = {"items": [{"producto_id": p, "cantidad": n} for p, n in items]}
    return c.post(ruta, json=cuerpo, headers=cabeceras)


def test_post_stock_descontar_devuelve_precios(cliente: TestClient, db_prueba: Path) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    r = _mov(cliente, "/stock/descontar", [(latte, 2)])
    assert r.status_code == 200
    assert r.json() == {"precios": {str(latte): 1100}}
    assert _stock(cliente, latte) == antes - 2


def test_post_stock_descontar_es_todo_o_nada(cliente: TestClient, db_prueba: Path) -> None:
    latte = _id_producto(db_prueba, "Latte")
    torta = _id_producto(db_prueba, "Torta de chocolate")
    antes = _stock(cliente, latte)
    r = _mov(cliente, "/stock/descontar", [(latte, 1), (torta, 99)])
    assert r.status_code == 409
    assert _stock(cliente, latte) == antes  # el Latte no quedó descontado


def test_post_stock_descontar_producto_inexistente(cliente: TestClient) -> None:
    assert _mov(cliente, "/stock/descontar", [(9999, 1)]).status_code == 404


def test_post_stock_descontar_sin_items(cliente: TestClient) -> None:
    r = cliente.post("/stock/descontar", json={"items": []}, headers={"Idempotency-Key": "k"})
    assert r.status_code == 422


def test_post_stock_reponer(cliente: TestClient, db_prueba: Path) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    assert _mov(cliente, "/stock/reponer", [(latte, 3)]).status_code == 204
    assert _stock(cliente, latte) == antes + 3


# ---------------- Idempotencia (ADR-0003) ----------------


@pytest.mark.parametrize("ruta", ["/stock/descontar", "/stock/reponer"])
def test_movimiento_sin_clave_se_rechaza(cliente: TestClient, db_prueba: Path, ruta) -> None:
    latte = _id_producto(db_prueba, "Latte")
    assert _mov(cliente, ruta, [(latte, 1)], clave=None).status_code == 422


def test_descontar_dos_veces_con_la_misma_clave_descuenta_una_vez(
    cliente: TestClient, db_prueba: Path
) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    r1 = _mov(cliente, "/stock/descontar", [(latte, 2)], clave="pedido-A")
    r2 = _mov(cliente, "/stock/descontar", [(latte, 2)], clave="pedido-A")  # reintento
    assert r1.status_code == r2.status_code == 200
    assert r1.json() == r2.json()
    assert _stock(cliente, latte) == antes - 2


def test_claves_distintas_son_operaciones_distintas(cliente: TestClient, db_prueba: Path) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    _mov(cliente, "/stock/descontar", [(latte, 1)], clave="A")
    _mov(cliente, "/stock/descontar", [(latte, 1)], clave="B")
    assert _stock(cliente, latte) == antes - 2


def test_misma_clave_con_otro_contenido_se_rechaza(cliente: TestClient, db_prueba: Path) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    _mov(cliente, "/stock/descontar", [(latte, 1)], clave="A")
    r = _mov(cliente, "/stock/descontar", [(latte, 5)], clave="A")
    assert r.status_code == 422
    assert "otro contenido" in r.json()["detail"]
    assert _stock(cliente, latte) == antes - 1


def test_reponer_dos_veces_con_la_misma_clave_repone_una_vez(
    cliente: TestClient, db_prueba: Path
) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    _mov(cliente, "/stock/reponer", [(latte, 3)], clave="anular-7")
    _mov(cliente, "/stock/reponer", [(latte, 3)], clave="anular-7")
    assert _stock(cliente, latte) == antes + 3


def test_revertir_un_descuento_repone_lo_descontado_una_sola_vez(
    cliente: TestClient, db_prueba: Path
) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    _mov(cliente, "/stock/descontar", [(latte, 4)], clave="A")
    assert cliente.post("/stock/revertir/A").status_code == 204
    assert cliente.post("/stock/revertir/A").status_code == 204  # reintento: no repone otra vez
    assert _stock(cliente, latte) == antes


def test_reintentar_un_descuento_ya_revertido_se_rechaza(
    cliente: TestClient, db_prueba: Path
) -> None:
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    _mov(cliente, "/stock/descontar", [(latte, 4)], clave="A")
    cliente.post("/stock/revertir/A")
    r = _mov(cliente, "/stock/descontar", [(latte, 4)], clave="A")
    assert r.status_code == 409  # no devuelve precios de un descuento que ya no existe
    assert _stock(cliente, latte) == antes


def test_revertir_antes_de_que_llegue_el_descuento_lo_bloquea(
    cliente: TestClient, db_prueba: Path
) -> None:
    """La compensación llega primero (el descuento se demoró en la red)."""
    latte = _id_producto(db_prueba, "Latte")
    antes = _stock(cliente, latte)
    assert cliente.post("/stock/revertir/A").status_code == 204  # no había nada que reponer
    r = _mov(cliente, "/stock/descontar", [(latte, 4)], clave="A")  # llega tarde
    assert r.status_code == 409
    assert "revertida" in r.json()["detail"]
    assert _stock(cliente, latte) == antes


def test_descuento_rechazado_no_consume_la_clave(cliente: TestClient, db_prueba: Path) -> None:
    """Si no hubo stock, no se registra nada: reintentar con la misma clave vuelve a evaluar."""
    torta = _id_producto(db_prueba, "Torta de chocolate")
    stock = _stock(cliente, torta)
    assert _mov(cliente, "/stock/descontar", [(torta, stock + 1)], clave="A").status_code == 409
    _mov(cliente, "/stock/reponer", [(torta, 1)], clave="R")
    assert _mov(cliente, "/stock/descontar", [(torta, stock + 1)], clave="A").status_code == 200
