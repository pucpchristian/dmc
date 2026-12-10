"""Punto de entrada de la API de CaféDMC (monolito modular, ver ADR 0002).

Ejecutar:  poetry run fastapi dev app/main.py
Docs:      http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import catalogo, clientes, pedidos

app = FastAPI(
    title="CaféDMC",
    description="API de pedidos de una cafetería. Dinero en céntimos (1050 = S/ 10.50).",
    version="0.1.0",
)

app.include_router(catalogo.router)
app.include_router(pedidos.router)
app.include_router(clientes.router)


@app.exception_handler(FileNotFoundError)
def base_no_existe(_: Request, exc: FileNotFoundError) -> JSONResponse:
    """Sin base de datos: 503 con el comando para crearla (en vez de un 500 sin JSON)."""
    return JSONResponse(status_code=503, content={"detail": str(exc)})
