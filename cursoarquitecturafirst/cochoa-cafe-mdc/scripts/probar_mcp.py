"""Cliente MCP de prueba (sin agente): lista las herramientas de un servidor y llama una.

Uso:
    poetry run python scripts/probar_mcp.py <servidor> [herramienta] [clave=valor ...]

<servidor>:
    - una URL que empieza con http (streamable-http), por ejemplo http://127.0.0.1:8765/mcp
    - o la ruta de un archivo .py, que se lanza como proceso hijo por stdio con el mismo
      Python que ejecuta este script

Los valores de clave=valor se interpretan como JSON si se puede (5, 2.5, true, [1,2]) y,
si no, como texto. Ejemplos:
    poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py
    poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py listar_archivos carpeta=docs
    poetry run python scripts/probar_mcp.py http://127.0.0.1:8765/mcp leer_archivo ruta=AGENTS.md
"""

import json
import os
import sys
from pathlib import Path
from typing import Any

import anyio
import httpx
from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError


def interpretar_argumentos(pares: list[str]) -> dict[str, Any]:
    """Convierte ["a=1", "b=hola"] en {"a": 1, "b": "hola"} (JSON si se puede, si no texto)."""
    argumentos: dict[str, Any] = {}
    for par in pares:
        clave, separador, valor = par.partition("=")
        if not separador or not clave:
            raise SystemExit(f"Argumento inválido {par!r}: se espera clave=valor")
        try:
            argumentos[clave] = json.loads(valor)
        except json.JSONDecodeError:
            argumentos[clave] = valor
    return argumentos


def destino(servidor: str) -> str | StdioServerParameters:
    """URL tal cual, o parámetros para lanzar el .py por stdio con este mismo Python."""
    if servidor.startswith("http"):
        return servidor
    archivo = Path(servidor).resolve()
    if not archivo.is_file():
        raise SystemExit(f"No existe el archivo del servidor: {archivo}")
    # sys.executable es el Python del entorno de Poetry tanto en Windows como en macOS;
    # se pasa el entorno completo para que lleguen variables como FS_RAIZ.
    return StdioServerParameters(
        command=sys.executable, args=[str(archivo)], env=dict(os.environ), cwd=Path.cwd()
    )


async def probar(servidor: str, herramienta: str | None, argumentos: dict[str, Any]) -> None:
    async with Client(destino(servidor)) as cliente:
        herramientas = await cliente.list_tools()
        print(f"Herramientas: {[h.name for h in herramientas.tools]}")
        if herramienta is None:
            return
        resultado = await cliente.call_tool(herramienta, argumentos)
        print(f"¿Error?: {resultado.is_error}")
        for bloque in resultado.content:
            print(getattr(bloque, "text", f"[bloque {bloque.type} sin texto]"))


def main() -> None:
    # La consola de Windows no siempre usa UTF-8: sin esto, "¿" o tildes pueden fallar.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    servidor = sys.argv[1]
    herramienta = sys.argv[2] if len(sys.argv) > 2 else None
    argumentos = interpretar_argumentos(sys.argv[3:])
    try:
        anyio.run(probar, servidor, herramienta, argumentos)
    except (ExceptionGroup, OSError, httpx.HTTPError, MCPError) as error:
        # anyio suele envolver el fallo de conexión en un ExceptionGroup: se muestran sus causas.
        causas = getattr(error, "exceptions", [error])
        detalle = "; ".join(f"{type(c).__name__}: {c}" for c in causas)
        raise SystemExit(f"No se pudo hablar con el servidor {servidor!r}: {detalle}") from None


if __name__ == "__main__":
    main()
