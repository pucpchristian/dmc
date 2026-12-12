"""Comunicación Pedidos -> Catálogo por HTTP (ADR-0003): fallos y compensaciones."""

import ast
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app import catalogo_cliente, pedidos
from app.db import conectar
from app.main import app
from app.modelos import EstadoPedido, Pedido
from scripts.crear_db import crear_db
from tests.conftest import catalogo

APP_DIR = Path(__file__).resolve().parent.parent / "app"


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CAFEDMC_DB", str(crear_db(tmp_path / "prueba.db")))
    return TestClient(app)


def _latte() -> dict:
    return next(p for p in catalogo().get("/productos").json() if p["nombre"] == "Latte")


def _pedir_latte(api: TestClient, cantidad: int = 2):
    return api.post(
        "/pedidos",
        json={"cliente_id": 1, "items": [{"producto_id": _latte()["id"], "cantidad": cantidad}]},
    )


def _catalogo_caido(monkeypatch: pytest.MonkeyPatch) -> None:
    """Simula el servicio Catálogo apagado: nadie escucha en ese puerto."""
    monkeypatch.setattr(
        catalogo_cliente, "crear_http",
        lambda: httpx.Client(base_url="http://127.0.0.1:9", timeout=0.5),
    )


# ---------------- Separación real ----------------


@pytest.mark.parametrize("modulo", ["pedidos.py", "clientes.py", "main.py"])
def test_servicio_pedidos_no_importa_el_catalogo(modulo: str) -> None:
    arbol = ast.parse((APP_DIR / modulo).read_text(encoding="utf-8"))
    importados = {
        n.module for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom) and n.module
    } | {
        a.name for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)
        for a in n.names if n.module == "app"
    }
    assert "app.catalogo" not in importados
    assert "catalogo" not in importados


def test_servicio_pedidos_no_lee_la_tabla_productos() -> None:
    codigo = (APP_DIR / "pedidos.py").read_text(encoding="utf-8").lower()
    assert "from productos" not in codigo
    assert "update productos" not in codigo


# ---------------- Catálogo caído ----------------


def test_crear_pedido_con_catalogo_caido_responde_503_y_no_guarda(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    latte_id = _latte()["id"]
    pedidos_antes = len(api.get("/pedidos").json())
    _catalogo_caido(monkeypatch)

    r = api.post(
        "/pedidos", json={"cliente_id": 1, "items": [{"producto_id": latte_id, "cantidad": 1}]}
    )

    assert r.status_code == 503
    assert "Catálogo no responde" in r.json()["detail"]
    monkeypatch.setattr(catalogo_cliente, "crear_http", lambda: catalogo())  # vuelve a estar
    assert len(api.get("/pedidos").json()) == pedidos_antes


def test_anular_con_catalogo_caido_responde_503_y_el_pedido_no_cambia(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    pedido = _pedir_latte(api, 3).json()
    stock = _latte()["stock"]

    def reponer_caido(self, *args):
        raise catalogo_cliente.CatalogoNoDisponible("El servicio Catálogo no responde")

    monkeypatch.setattr(catalogo_cliente.CatalogoCliente, "reponer_stock", reponer_caido)
    r = api.patch(f"/pedidos/{pedido['id']}/estado", json={"estado": "anulado"})

    assert r.status_code == 503
    assert api.get(f"/pedidos/{pedido['id']}").json()["estado"] == "pendiente"  # compensado
    assert _latte()["stock"] == stock


# ---------------- Compensaciones ----------------


def test_si_falla_guardar_el_pedido_se_repone_el_stock(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    stock = _latte()["stock"]

    def guardar_falla(*args, **kwargs):
        raise RuntimeError("fallo al guardar")

    monkeypatch.setattr(pedidos, "_guardar_pedido", guardar_falla)
    with pytest.raises(RuntimeError):
        _pedir_latte(api, 2)

    assert _latte()["stock"] == stock  # el Catálogo descontó y luego se compensó


def test_anular_con_lectura_desactualizada_no_repone_dos_veces(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Dos anulaciones simultáneas: la segunda llega con el estado viejo ('pendiente')."""
    pedido = _pedir_latte(api, 5).json()
    stock_tras_pedido = _latte()["stock"]
    r = api.patch(f"/pedidos/{pedido['id']}/estado", json={"estado": "anulado"})
    assert r.status_code == 200
    assert _latte()["stock"] == stock_tras_pedido + 5

    viejo = Pedido(**{**pedido, "estado": "pendiente"})
    # simula que esta petición leyó el pedido antes de que la otra lo anulara
    monkeypatch.setattr(pedidos, "obtener_pedido", lambda *a, **k: viejo)
    conn = conectar()
    try:
        with pytest.raises(pedidos.TransicionInvalida):
            pedidos.cambiar_estado(
                conn, pedido["id"], EstadoPedido.ANULADO,
                catalogo_cliente.CatalogoCliente(catalogo()),
            )
    finally:
        conn.close()

    assert _latte()["stock"] == stock_tras_pedido + 5  # no se repuso dos veces


# ---------------- Idempotencia de punta a punta ----------------


class _RespuestaPerdida(httpx.BaseTransport):
    """El Catálogo SÍ procesa la petición, pero la respuesta se pierde (timeout)
    las primeras `veces` que se llama a `ruta`."""

    def __init__(self, interno: httpx.BaseTransport, ruta: str, veces: int = 1) -> None:
        self.interno, self.ruta, self.veces = interno, ruta, veces
        self.llamadas: list[str] = []

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        interna = self.interno.handle_request(request)  # el Catálogo aplica el cambio
        self.llamadas.append(request.url.path)
        if request.url.path.startswith(self.ruta) and self.veces > 0:
            self.veces -= 1
            raise httpx.ReadTimeout("respuesta perdida (simulado)", request=request)
        return httpx.Response(  # copia con un cuerpo síncrono, como espera httpx.Client
            interna.status_code, headers=interna.headers, content=interna.read(),
            request=request,
        )


def _catalogo_que_pierde(monkeypatch: pytest.MonkeyPatch, ruta: str, veces: int = 1):
    transporte = _RespuestaPerdida(catalogo()._transport, ruta, veces)
    monkeypatch.setattr(
        catalogo_cliente, "crear_http",
        lambda: httpx.Client(transport=transporte, base_url="http://testserver"),
    )
    return transporte


def test_respuesta_perdida_al_descontar_se_reintenta_sin_descontar_dos_veces(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Caso 4: el Catálogo descontó pero Pedidos no recibió la respuesta."""
    stock = _latte()["stock"]
    latte_id = _latte()["id"]
    transporte = _catalogo_que_pierde(monkeypatch, "/stock/descontar", veces=1)

    r = api.post(
        "/pedidos", json={"cliente_id": 1, "items": [{"producto_id": latte_id, "cantidad": 2}]}
    )

    assert r.status_code == 201
    assert transporte.llamadas.count("/stock/descontar") == 2  # hubo reintento
    monkeypatch.setattr(catalogo_cliente, "crear_http", lambda: catalogo())
    assert _latte()["stock"] == stock - 2  # pero se descontó UNA vez


def test_reintento_del_usuario_con_la_misma_clave_no_duplica_el_pedido(api: TestClient) -> None:
    """Caso 5: el usuario repite POST /pedidos (doble clic o reintento tras un error)."""
    stock = _latte()["stock"]
    pedidos_antes = len(api.get("/pedidos").json())
    cuerpo = {"cliente_id": 1, "items": [{"producto_id": _latte()["id"], "cantidad": 2}]}
    cabecera = {"Idempotency-Key": "formulario-123"}

    r1 = api.post("/pedidos", json=cuerpo, headers=cabecera)
    r2 = api.post("/pedidos", json=cuerpo, headers=cabecera)

    assert r1.status_code == r2.status_code == 201
    assert r1.json() == r2.json()
    assert len(api.get("/pedidos").json()) == pedidos_antes + 1
    assert _latte()["stock"] == stock - 2


def test_misma_clave_de_pedido_con_otro_contenido_se_rechaza(api: TestClient) -> None:
    latte_id = _latte()["id"]
    cabecera = {"Idempotency-Key": "formulario-123"}
    api.post("/pedidos", headers=cabecera,
             json={"cliente_id": 1, "items": [{"producto_id": latte_id, "cantidad": 1}]})

    r = api.post("/pedidos", headers=cabecera,
                 json={"cliente_id": 1, "items": [{"producto_id": latte_id, "cantidad": 5}]})

    assert r.status_code == 422
    assert "otro contenido" in r.json()["detail"]


def test_sin_clave_cada_post_es_un_pedido_nuevo(api: TestClient) -> None:
    pedidos_antes = len(api.get("/pedidos").json())
    _pedir_latte(api, 1)
    _pedir_latte(api, 1)
    assert len(api.get("/pedidos").json()) == pedidos_antes + 2


def test_respuesta_perdida_al_anular_no_repone_dos_veces(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    pedido = _pedir_latte(api, 3).json()
    stock = _latte()["stock"]
    _catalogo_que_pierde(monkeypatch, "/stock/reponer", veces=1)

    r = api.patch(f"/pedidos/{pedido['id']}/estado", json={"estado": "anulado"})

    assert r.status_code == 200
    monkeypatch.setattr(catalogo_cliente, "crear_http", lambda: catalogo())
    assert _latte()["stock"] == stock + 3


def test_anular_otra_vez_tras_un_fallo_no_repone_dos_veces(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """El Catálogo repuso pero TODAS las respuestas se perdieron: Pedidos revierte el
    estado (503). Al anular de nuevo, la misma clave evita reponer otra vez."""
    pedido = _pedir_latte(api, 3).json()
    stock = _latte()["stock"]
    _catalogo_que_pierde(monkeypatch, "/stock/reponer", veces=99)
    r = api.patch(f"/pedidos/{pedido['id']}/estado", json={"estado": "anulado"})
    assert r.status_code == 503
    assert api.get(f"/pedidos/{pedido['id']}").json()["estado"] == "pendiente"

    monkeypatch.setattr(catalogo_cliente, "crear_http", lambda: catalogo())  # vuelve la red
    assert _latte()["stock"] == stock + 3  # el Catálogo sí había repuesto
    r = api.patch(f"/pedidos/{pedido['id']}/estado", json={"estado": "anulado"})
    assert r.status_code == 200
    assert _latte()["stock"] == stock + 3  # no se repuso dos veces
