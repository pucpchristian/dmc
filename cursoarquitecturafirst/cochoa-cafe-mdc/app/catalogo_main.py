"""Servicio Catálogo de CaféDMC: proceso independiente (ADR-0003).

Ejecutar:  poetry run fastapi dev app/catalogo_main.py --port 8001
Docs:      http://127.0.0.1:8001/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import catalogo

app = FastAPI(
    title="CaféDMC · Catálogo",
    description="Menú, precios y stock. Dinero en céntimos (1050 = S/ 10.50).",
    version="0.1.0",
)

app.include_router(catalogo.router)
app.include_router(catalogo.router_stock)


@app.exception_handler(FileNotFoundError)
def base_no_existe(_: Request, exc: FileNotFoundError) -> JSONResponse:
    """Sin base de datos: 503 con el comando para crearla."""
    return JSONResponse(status_code=503, content={"detail": str(exc)})
