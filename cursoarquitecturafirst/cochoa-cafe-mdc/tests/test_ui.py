"""Pruebas de la pantalla Streamlit con AppTest, contra los DOS servicios reales
(Pedidos y Catálogo) levantados en hilos y puertos propios, hablando por HTTP."""

import os
import socket
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest
import uvicorn
from streamlit.testing.v1 import AppTest

from scripts.crear_db import crear_db

APP = str(Path(__file__).resolve().parent.parent / "ui" / "streamlit_app.py")


def _puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def api_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    monkeypatch.setenv("CAFEDMC_DB", str(crear_db(tmp_path / "prueba.db")))
    yield from _levantar_api(monkeypatch)


@pytest.fixture
def api_sin_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    """API levantada pero sin base: responde 500 en texto plano (no JSON)."""
    monkeypatch.setenv("CAFEDMC_DB", str(tmp_path / "no_existe.db"))
    yield from _levantar_api(monkeypatch)


def _levantar(app) -> tuple[str, uvicorn.Server, threading.Thread]:
    puerto = _puerto_libre()
    server = uvicorn.Server(uvicorn.Config(app, port=puerto, log_level="error"))
    hilo = threading.Thread(target=server.run, daemon=True)
    hilo.start()
    url = f"http://127.0.0.1:{puerto}"
    for _ in range(50):
        try:
            httpx.get(f"{url}/openapi.json", timeout=1)
            break
        except httpx.HTTPError:
            time.sleep(0.1)
    return url, server, hilo


def _levantar_api(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    from app import catalogo_cliente
    from app.catalogo_main import app as catalogo_app
    from app.main import app

    url_catalogo, srv_cat, hilo_cat = _levantar(catalogo_app)
    # Pedidos -> Catálogo por HTTP real (anula el atajo en proceso de conftest.py)
    monkeypatch.setattr(
        catalogo_cliente, "crear_http", lambda: httpx.Client(base_url=url_catalogo, timeout=5)
    )
    url_api, srv_api, hilo_api = _levantar(app)
    monkeypatch.setenv("CAFEDMC_API", url_api)
    monkeypatch.setenv("CAFEDMC_CATALOGO", url_catalogo)
    yield url_api
    for srv, hilo in ((srv_api, hilo_api), (srv_cat, hilo_cat)):
        srv.should_exit = True
        hilo.join(timeout=5)


def _pantalla() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=15)
    at.run()
    assert not at.exception, at.exception
    return at


def test_sin_servicios_muestra_error_y_no_se_cae(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAFEDMC_API", f"http://127.0.0.1:{_puerto_libre()}")
    monkeypatch.setenv("CAFEDMC_CATALOGO", f"http://127.0.0.1:{_puerto_libre()}")
    at = _pantalla()
    errores = " ".join(e.value for e in at.error)
    assert "catalogo_main.py" in errores  # indica cómo levantar el Catálogo
    assert "app/main.py" in errores       # y cómo levantar Pedidos


def test_sin_base_de_datos_muestra_como_crearla_y_no_se_cae(api_sin_db: str) -> None:
    at = _pantalla()
    assert any("crear_db.py" in e.value for e in at.error)
    at.text_input(key="nombre_nuevo").input("Rosa")
    at.button[0].click().run()  # Registrar cliente con la base inexistente
    assert not at.exception, at.exception
    assert any("crear_db.py" in e.value for e in at.error)


def test_menu_muestra_productos_con_precio_en_soles(api_url: str) -> None:
    at = _pantalla()
    menu = at.dataframe[0].value
    assert len(menu) == 8
    assert "S/ 11.00" in set(menu["Precio"])


def test_menu_filtra_por_categoria(api_url: str) -> None:
    at = _pantalla()
    at.selectbox[0].select("Pastelería").run()
    assert set(at.dataframe[0].value["Categoría"]) == {"Pastelería"}


def test_hacer_pedido_desde_la_pantalla(api_url: str) -> None:
    at = _pantalla()
    productos = httpx.get(f"{os.environ['CAFEDMC_CATALOGO']}/productos").json()
    latte = next(p for p in productos if p["nombre"] == "Latte")
    at.number_input(key=f"cant_{latte['id']}").set_value(2)
    at.button[1].click().run()  # [0] = Registrar cliente, [1] = Confirmar pedido

    assert not at.exception
    assert any("Total: S/ 22.00" in s.value for s in at.success)


def test_cada_pedido_confirmado_usa_una_clave_nueva(api_url: str) -> None:
    at = _pantalla()
    productos = httpx.get(f"{os.environ['CAFEDMC_CATALOGO']}/productos").json()
    latte = next(p for p in productos if p["nombre"] == "Latte")
    antes = len(httpx.get(f"{api_url}/pedidos").json())
    for _ in range(2):  # dos pedidos iguales seguidos: son dos pedidos distintos
        at.number_input(key=f"cant_{latte['id']}").set_value(1)
        at.button[1].click().run()
    assert len(httpx.get(f"{api_url}/pedidos").json()) == antes + 2


def test_pedido_vacio_muestra_aviso(api_url: str) -> None:
    at = _pantalla()
    at.button[1].click().run()
    assert any("al menos un producto" in w.value for w in at.warning)


def test_mis_pedidos_muestra_los_pedidos_del_cliente(api_url: str) -> None:
    ana = httpx.get(f"{api_url}/clientes", params={"email": "ana@ejemplo.com"}).json()[0]
    at = _pantalla()
    at.number_input(key="mis_pedidos_id").set_value(ana["id"])
    at.button(key="ver_mis_pedidos").click().run()

    assert not at.exception
    assert any("2 pedido(s) de Ana Torres" in m.value for m in at.markdown)


def test_mis_pedidos_cliente_inexistente_muestra_error(api_url: str) -> None:
    at = _pantalla()
    at.number_input(key="mis_pedidos_id").set_value(9999)
    at.button(key="ver_mis_pedidos").click().run()

    assert not at.exception
    assert any("El cliente 9999 no existe" in e.value for e in at.error)


def test_aviso_temprano_de_email_duplicado(api_url: str) -> None:
    at = _pantalla()
    at.text_input(key="email_nuevo").input("ANA@ejemplo.com").run()
    assert any("ya está registrado" in w.value for w in at.warning)
