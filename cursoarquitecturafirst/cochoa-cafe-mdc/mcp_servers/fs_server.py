"""Servidor MCP "cafe-archivos": lectura segura de los archivos del proyecto CaféDMC.

Solo lectura y solo dentro del proyecto. Nunca expone .env, .git, .venv, data/ ni otras
carpetas protegidas (ver AGENTS.md).

Ejecutar:
    poetry run python mcp_servers/fs_server.py          # stdio (lo lanza el cliente MCP)
    poetry run python mcp_servers/fs_server.py --http   # streamable-http en 127.0.0.1:8765/mcp

Importante: stdout es el canal del protocolo en modo stdio. Nunca usar print(); los
mensajes van al log (stderr).
"""

import logging
import os
import sys
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

RAIZ = Path(os.environ.get("FS_RAIZ", Path(__file__).resolve().parent.parent)).resolve()
BLOQUEADOS = {".env", ".git", ".venv", "data", ".chroma", "logs", "__pycache__"}
TAMANO_MAXIMO = 100_000  # bytes

logging.basicConfig(
    stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s"
)
log = logging.getLogger("cafe-archivos")

mcp = MCPServer(
    "cafe-archivos",
    instructions=(
        "Lectura de los archivos del proyecto CaféDMC (código, pruebas, documentación). "
        "Usa listar_archivos para explorar carpetas y leer_archivo para ver un archivo. "
        "Las rutas son relativas a la raíz del proyecto. Es de solo lectura y no da acceso "
        "a secretos (.env), datos (data/) ni carpetas internas (.git, .venv)."
    ),
)


def _ruta_segura(relativa: str) -> Path:
    """Resuelve `relativa` dentro de RAIZ (siguiendo '..' y enlaces simbólicos).

    Lanza ToolError si la ruta final queda fuera del proyecto o si alguna de sus partes
    es una carpeta o archivo protegido.
    """
    ruta = (RAIZ / relativa).resolve()
    try:
        partes = ruta.relative_to(RAIZ).parts
    except ValueError:
        log.warning("Ruta fuera del proyecto rechazada: %r", relativa)
        raise ToolError(f"Acceso denegado: '{relativa}' está fuera del proyecto") from None
    if BLOQUEADOS.intersection(partes):
        log.warning("Ruta protegida rechazada: %r", relativa)
        raise ToolError(f"Acceso denegado: '{relativa}' es una carpeta o archivo protegido")
    return ruta


@mcp.tool()
def listar_archivos(carpeta: str = ".") -> list[str]:
    """Lista el contenido de una carpeta del proyecto CaféDMC.

    Args:
        carpeta: ruta relativa a la raíz del proyecto, por ejemplo "app" o "docs/adr".
            Por defecto, la raíz (".").

    Returns:
        Nombres ordenados alfabéticamente. Las carpetas terminan en "/" (por ejemplo
        "tests/"). No incluye carpetas ni archivos protegidos (.env, .git, .venv, data, ...).
    """
    ruta = _ruta_segura(carpeta)
    if not ruta.is_dir():
        raise ToolError(f"'{carpeta}' no existe o no es una carpeta")
    nombres = sorted(
        f"{hijo.name}/" if hijo.is_dir() else hijo.name
        for hijo in ruta.iterdir()
        if hijo.name not in BLOQUEADOS
    )
    log.info("listar_archivos(%r): %d entradas", carpeta, len(nombres))
    return nombres


@mcp.tool()
def leer_archivo(ruta: str) -> str:
    """Devuelve el contenido de texto (UTF-8) de un archivo del proyecto CaféDMC.

    Args:
        ruta: ruta relativa a la raíz del proyecto, por ejemplo "app/pedidos.py" o
            "AGENTS.md". Usa listar_archivos para descubrir las rutas.

    Returns:
        El texto completo del archivo. Falla si el archivo no existe, es una carpeta,
        supera 100 000 bytes, no es texto UTF-8 o está protegido.
    """
    archivo = _ruta_segura(ruta)
    if not archivo.is_file():
        raise ToolError(f"'{ruta}' no existe o no es un archivo")
    tamano = archivo.stat().st_size
    if tamano > TAMANO_MAXIMO:
        raise ToolError(
            f"'{ruta}' es demasiado grande ({tamano} bytes; máximo {TAMANO_MAXIMO})"
        )
    try:
        texto = archivo.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ToolError(f"'{ruta}' no es un archivo de texto UTF-8") from None
    log.info("leer_archivo(%r): %d bytes", ruta, tamano)
    return texto


def main() -> None:
    if "--http" in sys.argv[1:]:
        log.info("cafe-archivos por streamable-http en http://127.0.0.1:8765/mcp (raíz %s)", RAIZ)
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
    else:
        log.info("cafe-archivos por stdio (raíz %s)", RAIZ)
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
