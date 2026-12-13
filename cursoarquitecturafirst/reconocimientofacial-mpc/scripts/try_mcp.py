"""Cliente MCP de prueba (sin agente): arranca un servidor y llama sus herramientas.

Uso:  poetry run python scripts/try_mcp.py mcp_servers/fs_server.py
      poetry run python scripts/try_mcp.py mcp_servers/fs_server.py read_file path=AGENTS.md
      poetry run python scripts/try_mcp.py mcp_servers/db_server.py geofence_summary days=7
      poetry run python scripts/try_mcp.py http://127.0.0.1:8765/mcp
"""
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters


async def main(server: str, tool: str | None, arguments: dict) -> None:
    target = server if server.startswith("http") else StdioServerParameters(command=sys.executable, args=[server])
    async with Client(target) as client:
        tools = await client.list_tools()
        print("Herramientas:", [t.name for t in tools.tools])
        if tool:
            result = await client.call_tool(tool, arguments)
            print("¿Error?:", result.is_error)
            for block in result.content:
                print(getattr(block, "text", block))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # consolas de Windows (cp1252)
    if len(sys.argv) < 2:
        sys.exit("Indica el servidor: scripts/try_mcp.py mcp_servers/fs_server.py")
    args = {}
    for pair in sys.argv[3:]:  # argumentos como clave=valor (funciona igual en Windows)
        key, _, value = pair.partition("=")
        try:
            args[key] = json.loads(value)  # números: days=7
        except json.JSONDecodeError:
            args[key] = value  # textos: path=AGENTS.md
    asyncio.run(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, args))
