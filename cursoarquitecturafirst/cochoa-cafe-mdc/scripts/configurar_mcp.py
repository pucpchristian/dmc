"""Genera la configuración MCP del proyecto para Claude Code, Antigravity, Gemini CLI y Codex.

Uso (desde la raíz del proyecto):
    poetry run python scripts/configurar_mcp.py

Solo incluye los servidores de SERVIDORES cuyo archivo existe. Cada uno se lanza con el
Python actual (sys.executable: con `poetry run` es el de .venv) y la ruta absoluta del
servidor, así funciona igual en Windows y macOS sin depender del PATH.

Los archivos generados están en .gitignore porque contienen rutas de esta máquina.
En los JSON que ya existan se conservan las demás claves y solo se reemplaza
mcpServers (y context.fileName en Gemini); el TOML de Codex se reescribe completo.
"""

import json
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent

SERVIDORES = {
    "cafe-archivos": "mcp_servers/fs_server.py",
    "cafe-db": "mcp_servers/db_server.py",
    "cafe-contexto": "mcp_servers/rag_server.py",
}

CLAUDE = RAIZ / ".mcp.json"
ANTIGRAVITY = RAIZ / ".agents" / "mcp_config.json"
GEMINI = RAIZ / ".gemini" / "settings.json"
CODEX = RAIZ / ".codex" / "config.toml"


def servidores_existentes(python: str) -> dict[str, dict[str, Any]]:
    """{nombre: {"command": python, "args": [ruta absoluta]}} de los servidores presentes."""
    return {
        nombre: {"command": python, "args": [str((RAIZ / relativa).resolve())]}
        for nombre, relativa in SERVIDORES.items()
        if (RAIZ / relativa).is_file()
    }


def escribir_json(archivo: Path, cambios: dict[str, Any]) -> None:
    """Fusiona `cambios` (primer nivel) sobre el JSON existente, si lo hay, y lo guarda."""
    datos: dict[str, Any] = {}
    if archivo.is_file():
        try:
            datos = json.loads(archivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"⚠️  {archivo} no era JSON válido; se reescribe.", file=sys.stderr)
    datos.update(cambios)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def toml_codex(servidores: dict[str, dict[str, Any]]) -> str:
    """Una tabla [mcp_servers.<nombre>] por servidor.

    json.dumps produce cadenas TOML válidas: comillas dobles, barras invertidas de
    Windows escapadas (\\\\) y caracteres no ASCII como \\uXXXX.
    """
    bloques = ["# Generado por scripts/configurar_mcp.py: no editar a mano.\n"]
    for nombre, cfg in servidores.items():
        bloques.append(
            f"[mcp_servers.{json.dumps(nombre)}]\n"
            f"command = {json.dumps(cfg['command'])}\n"
            f"args = [{', '.join(json.dumps(a) for a in cfg['args'])}]\n"
            "startup_timeout_sec = 30\n"
        )
    return "\n".join(bloques)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # el ✅ falla en consolas de Windows sin UTF-8
    sys.stderr.reconfigure(encoding="utf-8")
    python = sys.executable
    servidores = servidores_existentes(python)
    if not servidores:
        raise SystemExit("No se encontró ningún servidor en mcp_servers/: no se escribió nada.")
    if ".venv" not in Path(python).parts:
        print(f"⚠️  {python} no es el Python de .venv: ejecuta con `poetry run`.", file=sys.stderr)

    escribir_json(CLAUDE, {"mcpServers": servidores})
    escribir_json(ANTIGRAVITY, {"mcpServers": servidores})
    contexto = {}
    if GEMINI.is_file():
        try:
            contexto = json.loads(GEMINI.read_text(encoding="utf-8")).get("context", {})
        except json.JSONDecodeError:
            pass
    escribir_json(GEMINI, {"context": {**contexto, "fileName": ["AGENTS.md"]}, "mcpServers": servidores})
    CODEX.parent.mkdir(parents=True, exist_ok=True)
    CODEX.write_text(toml_codex(servidores), encoding="utf-8")

    print(f"✅ Configuración escrita para: {', '.join(servidores)}")
    for archivo in (CLAUDE, ANTIGRAVITY, GEMINI, CODEX):
        print(f"   {archivo.relative_to(RAIZ).as_posix()}")
    print(f"   Python: {python}")


if __name__ == "__main__":
    main()
