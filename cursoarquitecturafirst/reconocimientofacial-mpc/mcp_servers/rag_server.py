"""Servidor MCP de CONTEXTO: búsqueda semántica en el código, la documentación y los requerimientos."""
import logging
import sys
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # para importar rag/
from rag.search import search

logging.basicConfig(level=logging.INFO)
mcp = MCPServer("asistencia-contexto",
                instructions="Busca código, reglas de negocio y documentación antes de modificar el proyecto.")


@mcp.tool()
def search_code(query: str, amount: int = 4, kind: Literal["python", "markdown", "sql"] | None = None) -> list[dict]:
    """Busca por significado en código, docs y requerimientos (RN, HU), con filtro opcional por tipo."""
    try:
        return search(query, n=max(1, min(amount, 8)), kind=kind)
    except RuntimeError as e:
        raise ToolError(str(e)) from e


if __name__ == "__main__":
    mcp.run()
