"""Cliente HTTP del servicio Catálogo, usado por el servicio Pedidos (ADR-0003).

Pedidos ya no importa app.catalogo ni lee la tabla productos: todo pasa por HTTP.
La URL se toma de CAFEDMC_CATALOGO (por defecto http://127.0.0.1:8001).
"""

import os
from collections.abc import Iterator
from typing import Annotated

import httpx
from fastapi import Depends

from app.modelos import PreciosDescontados, Producto

URL_POR_DEFECTO = "http://127.0.0.1:8001"
TIMEOUT_SEGUNDOS = 5
REINTENTOS = 2  # solo para operaciones idempotentes (con clave): reintentar es seguro


class CatalogoNoDisponible(Exception):
    """El servicio Catálogo no respondió o respondió con un error inesperado."""


class ProductoNoEncontrado(Exception):
    """El Catálogo respondió 404."""


class StockRechazado(Exception):
    """El Catálogo respondió 409: sin stock suficiente o producto inactivo."""


class ClaveReutilizada(Exception):
    """La misma clave de idempotencia se usó con otro contenido (422)."""


def url_catalogo() -> str:
    return os.environ.get("CAFEDMC_CATALOGO", URL_POR_DEFECTO)


def crear_http() -> httpx.Client:
    """Fábrica del cliente HTTP; las pruebas la reemplazan por un TestClient."""
    return httpx.Client(base_url=url_catalogo(), timeout=TIMEOUT_SEGUNDOS)


def _detalle(r: httpx.Response) -> str:
    try:
        return str(r.json().get("detail", r.text))
    except ValueError:
        return r.text


class CatalogoCliente:
    def __init__(self, http: httpx.Client) -> None:
        self._http = http
        self._productos: dict[int, Producto] = {}  # caché por petición

    def _llamar(
        self, metodo: str, ruta: str, reintentos: int = 0, **kwargs
    ) -> httpx.Response:
        """Una llamada; con `reintentos`, repite ante fallos de red o 5xx."""
        for intento in range(reintentos + 1):
            try:
                r = self._http.request(metodo, ruta, **kwargs)
            except httpx.HTTPError as e:
                error = CatalogoNoDisponible(f"El servicio Catálogo no responde: {e}")
                if intento < reintentos:
                    continue
                raise error from e
            if r.status_code >= 500 and intento < reintentos:
                continue
            break
        if r.status_code == 404:
            raise ProductoNoEncontrado(_detalle(r))
        if r.status_code == 409:
            raise StockRechazado(_detalle(r))
        if r.status_code == 422:
            raise ClaveReutilizada(_detalle(r))
        if r.status_code >= 400:
            raise CatalogoNoDisponible(f"Catálogo respondió {r.status_code}: {_detalle(r)}")
        return r

    def producto(self, producto_id: int) -> Producto:
        if producto_id not in self._productos:
            r = self._llamar("GET", f"/productos/{producto_id}")
            self._productos[producto_id] = Producto(**r.json())
        return self._productos[producto_id]

    def descontar_stock(self, clave: str, items: list[tuple[int, int]]) -> dict[int, int]:
        """Descuenta una sola vez por `clave` y devuelve {producto_id: precio}."""
        r = self._llamar(
            "POST", "/stock/descontar", reintentos=REINTENTOS,
            json=_cuerpo(items), headers={"Idempotency-Key": clave},
        )
        return PreciosDescontados(**r.json()).precios

    def reponer_stock(self, clave: str, items: list[tuple[int, int]]) -> None:
        """Repone una sola vez por `clave`."""
        self._llamar(
            "POST", "/stock/reponer", reintentos=REINTENTOS,
            json=_cuerpo(items), headers={"Idempotency-Key": clave},
        )

    def revertir_descuento(self, clave: str) -> None:
        """Compensa el descuento hecho con `clave` (seguro aunque nunca se hubiera aplicado)."""
        self._llamar("POST", f"/stock/revertir/{clave}", reintentos=REINTENTOS)


def _cuerpo(items: list[tuple[int, int]]) -> dict:
    return {"items": [{"producto_id": p, "cantidad": c} for p, c in items]}


def obtener_catalogo() -> Iterator[CatalogoCliente]:
    """Dependencia para FastAPI: un cliente por petición, cerrado al terminar."""
    http = crear_http()
    try:
        yield CatalogoCliente(http)
    finally:
        http.close()


Catalogo = Annotated[CatalogoCliente, Depends(obtener_catalogo)]
