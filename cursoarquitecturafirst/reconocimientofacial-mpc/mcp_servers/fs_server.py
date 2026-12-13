"""Servidor MCP de ARCHIVOS: el agente puede listar y leer archivos del proyecto.

Seguridad (privilegio mínimo):
  - Solo dentro de la carpeta raíz del proyecto (bloquea ../ y rutas absolutas).
  - Nunca entrega secretos ni carpetas internas (.env, .git, .venv, data/, logs/).
  - Lectura con tamaño máximo; escritura exclusiva de notas nuevas en docs/notas/.
IMPORTANTE: en un servidor stdio NO uses print(): stdout es el canal del protocolo.
"""
import logging
import os
import re
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

ROOT = Path(os.environ.get("FS_ROOT", Path(__file__).resolve().parent.parent)).resolve()
BLOCKED = {".env", ".git", ".venv", "data", ".chroma", "logs", "__pycache__", ".mcp.json", ".codex", ".gemini"}
MAX_BYTES = 100_000

logging.basicConfig(level=logging.INFO)  # los logs van a stderr, no a stdout
log = logging.getLogger("fs_server")

mcp = MCPServer("asistencia-archivos",
                instructions="Lee archivos y guarda notas del Módulo de Asistencia Omnicanal.")


def _safe_path(relative: str) -> Path:
    """Convierte una ruta relativa en absoluta y verifica que siga dentro de ROOT."""
    if Path(relative).is_absolute():
        raise ToolError(f"Acceso denegado: '{relative}' es una ruta absoluta")
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT):
        raise ToolError(f"Acceso denegado: '{relative}' está fuera del proyecto")
    if BLOCKED & set(target.relative_to(ROOT).parts):
        raise ToolError(f"Acceso denegado: '{relative}' es una carpeta o archivo protegido")
    return target


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def list_files(folder: str = ".") -> list[str]:
    """Lista archivos y carpetas dentro de una carpeta del proyecto (ruta relativa)."""
    base = _safe_path(folder)
    if not base.is_dir():
        raise ToolError(f"'{folder}' no es una carpeta")
    log.info("list_files %s", folder)
    return sorted(p.name + ("/" if p.is_dir() else "") for p in base.iterdir() if p.name not in BLOCKED)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_file(path: str) -> str:
    """Devuelve el contenido de un archivo de texto del proyecto (ruta relativa)."""
    file = _safe_path(path)
    if not file.is_file():
        raise ToolError(f"'{path}' no existe o no es un archivo")
    if file.stat().st_size > MAX_BYTES:
        raise ToolError(f"'{path}' supera {MAX_BYTES} bytes; pide una parte más pequeña")
    log.info("read_file %s", path)
    return file.read_text(encoding="utf-8", errors="replace")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_text(pattern: str) -> list[str]:
    """Busca texto literal en archivos .py, .md y .sql y devuelve hasta 30 líneas."""
    matches = []
    for file in ROOT.rglob("*"):
        relative = file.relative_to(ROOT)
        if BLOCKED.intersection(relative.parts) or file.suffix not in {".py", ".md", ".sql"}:
            continue
        try:
            safe = _safe_path(str(relative))
            if not safe.is_file() or safe.stat().st_size > MAX_BYTES:
                continue
            for number, line in enumerate(safe.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if pattern in line:
                    matches.append(f"{relative.as_posix()}:{number}: {line}")
                    if len(matches) == 30:
                        return matches
        except (ToolError, OSError):
            continue
    return matches


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def find_rule(rule_id: str) -> str:
    """Devuelve el texto de una regla de negocio (por ejemplo RN-017-A) del catálogo de requerimientos."""
    if not re.fullmatch(r"RN-\d{3}[A-Z]?(-[A-Z0-9]+)?", rule_id):
        raise ToolError("Identificador inválido: usa el formato RN-017 o RN-017-A")
    catalog = read_file("docs/requerimientos/03-reglas-de-negocio.md")
    blocks = catalog.split("\n**")
    for block in blocks:
        if block.startswith(f"{rule_id}**"):
            return ("**" + block).split("\n---")[0].strip()
    raise ToolError(f"No se encontró la regla {rule_id}")


@mcp.tool(annotations=ToolAnnotations(destructive_hint=False))
def save_note(name: str, text: str) -> str:
    """Crea una nota Markdown nueva en docs/notas, sin sobrescribir otras notas."""
    if not re.fullmatch(r"[a-z0-9-]{1,40}", name):
        raise ToolError("Nombre inválido: usa entre 1 y 40 letras minúsculas, números o guiones")
    if len(text) > 5000:
        raise ToolError("La nota no puede superar 5000 caracteres")
    directory = ROOT / "docs" / "notas"
    if directory.resolve() != directory:
        raise ToolError("El directorio de notas no puede contener enlaces simbólicos")
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{name}.md"
    try:
        with target.open("x", encoding="utf-8") as file:
            file.write(text)
    except FileExistsError as exc:
        raise ToolError(f"La nota '{name}' ya existe") from exc
    return f"docs/notas/{name}.md"


@mcp.resource("adr://lista", mime_type="text/plain")
def adr_list() -> str:
    """Lista de decisiones de arquitectura (ADR) del proyecto."""
    return "\n".join(sorted(p.name for p in (ROOT / "docs" / "adr").glob("*.md")))


if __name__ == "__main__":
    import sys

    if "--http" in sys.argv:  # modo remoto: http://127.0.0.1:8765/mcp
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
    else:
        mcp.run()  # modo local: stdio
