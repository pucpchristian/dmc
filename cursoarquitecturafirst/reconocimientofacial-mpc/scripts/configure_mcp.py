"""Genera la configuración MCP del proyecto para Claude Code, Antigravity (Gemini) y Codex.

Usa rutas ABSOLUTAS al Python del entorno de Poetry (.venv), así el agente
no necesita tener 'poetry' en su PATH. Funciona igual en Windows, macOS y Linux.

Uso:  poetry run python scripts/configure_mcp.py            (todos los servidores existentes)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYTHON = Path(sys.executable)  # al correr con 'poetry run' es el Python de .venv

SERVERS = {
    "asistencia-archivos": "mcp_servers/fs_server.py",
    "asistencia-db": "mcp_servers/db_server.py",
    "asistencia-contexto": "mcp_servers/rag_server.py",
}


def main() -> None:
    active = {n: ROOT / r for n, r in SERVERS.items() if (ROOT / r).exists()}
    assert active, "No hay servidores en mcp_servers/. Crea primero fs_server.py"
    block = {n: {"command": str(PYTHON), "args": [str(r)]} for n, r in active.items()}

    # Claude Code: .mcp.json (alcance de proyecto)
    (ROOT / ".mcp.json").write_text(json.dumps({"mcpServers": block}, indent=2), encoding="utf-8")

    # Antigravity (IDE, app y CLI 'agy'): .agents/mcp_config.json (lee AGENTS.md por sí solo)
    (ROOT / ".agents").mkdir(exist_ok=True)
    (ROOT / ".agents" / "mcp_config.json").write_text(json.dumps({"mcpServers": block}, indent=2), encoding="utf-8")

    # Gemini CLI: .gemini/settings.json
    (ROOT / ".gemini").mkdir(exist_ok=True)
    gemini = {"context": {"fileName": ["AGENTS.md"]}, "mcpServers": block}
    (ROOT / ".gemini" / "settings.json").write_text(json.dumps(gemini, indent=2), encoding="utf-8")

    # Codex: .codex/config.toml (Codex solo lo carga si el proyecto es "trusted")
    (ROOT / ".codex").mkdir(exist_ok=True)
    toml = []
    for n, cfg in block.items():
        toml += [f"[mcp_servers.{n}]", f"command = {json.dumps(cfg['command'])}",
                 f"args = {json.dumps(cfg['args'])}", "startup_timeout_sec = 30", ""]
    (ROOT / ".codex" / "config.toml").write_text("\n".join(toml), encoding="utf-8")

    print("Configuración escrita para:", ", ".join(active))
    print("   Claude Code  → .mcp.json")
    print("   Antigravity  → .agents/mcp_config.json")
    print("   Codex        → .codex/config.toml")
    print("   Gemini CLI   → .gemini/settings.json")
    print("   Python del entorno:", PYTHON)


if __name__ == "__main__":
    main()
