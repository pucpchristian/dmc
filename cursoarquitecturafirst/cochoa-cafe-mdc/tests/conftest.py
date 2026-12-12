import pytest
from fastapi.testclient import TestClient

from app import catalogo_cliente
from app.catalogo_main import app as catalogo_app


@pytest.fixture(autouse=True)
def catalogo_en_proceso(monkeypatch: pytest.MonkeyPatch) -> None:
    """El servicio Pedidos llama al Catálogo por HTTP; en las pruebas esas llamadas
    van a la app Catálogo real dentro del mismo proceso (sin levantar el puerto 8001).
    Usa la misma base que indique CAFEDMC_DB en cada prueba."""
    monkeypatch.setattr(catalogo_cliente, "crear_http", lambda: TestClient(catalogo_app))


def catalogo() -> TestClient:
    """Cliente del servicio Catálogo para que las pruebas consulten menú y stock."""
    return TestClient(catalogo_app)
