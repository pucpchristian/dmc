"""Servicio Pedidos de CaféDMC: clientes, pedidos y reportes (ADR-0003).

El Catálogo es otro proceso (app/catalogo_main.py, puerto 8001); este servicio
le pide precio, nombre y stock por HTTP (app/catalogo_cliente.py).

Ejecutar:  poetry run fastapi dev app/main.py            (puerto 8000)
Docs:      http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import clientes, pedidos
from app.catalogo_cliente import CatalogoNoDisponible

app = FastAPI(
    title="CaféDMC",
    description="Servicio Pedidos de una cafetería. Dinero en céntimos (1050 = S/ 10.50).",
    version="0.2.0",
)

app.include_router(pedidos.router)
app.include_router(clientes.router)


@app.exception_handler(FileNotFoundError)
def base_no_existe(_: Request, exc: FileNotFoundError) -> JSONResponse:
    """Sin base de datos: 503 con el comando para crearla (en vez de un 500 sin JSON)."""
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(CatalogoNoDisponible)
def catalogo_caido(_: Request, exc: CatalogoNoDisponible) -> JSONResponse:
    """El Catálogo no responde: 503 en vez de un 500."""
    return JSONResponse(status_code=503, content={"detail": str(exc)})
