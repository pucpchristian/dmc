"""Pruebas del servidor MCP "cafe-archivos" (mcp_servers/fs_server.py).

Usan un proyecto falso en tmp_path: nunca se lee el .env ni data/ reales.
"""

import anyio
import pytest
from mcp import Client
from mcp.server.mcpserver.exceptions import ToolError

from mcp_servers import fs_server
from mcp_servers.fs_server import (
    TAMANO_MAXIMO,
    _ruta_segura,
    leer_archivo,
    listar_archivos,
)


@pytest.fixture
def raiz(tmp_path, monkeypatch):
    """Proyecto falso con archivos normales, protegidos y casos borde."""
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text("print('hola café')\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# Reglas\n", encoding="utf-8")
    (tmp_path / ".env").write_text("SECRETO=1\n", encoding="utf-8")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "cafedmc.db").write_bytes(b"SQLite")
    (tmp_path / ".git").mkdir()
    (tmp_path / "app" / "__pycache__").mkdir()
    (tmp_path / "grande.txt").write_text("x" * (TAMANO_MAXIMO + 1), encoding="utf-8")
    (tmp_path / "imagen.bin").write_bytes(b"\xff\xfe\x00\x81")
    monkeypatch.setattr(fs_server, "RAIZ", tmp_path.resolve())
    return tmp_path.resolve()


# --- _ruta_segura -----------------------------------------------------------------


def test_ruta_segura_resuelve_dentro_del_proyecto(raiz):
    assert _ruta_segura("app/main.py") == raiz / "app" / "main.py"
    assert _ruta_segura("app/../AGENTS.md") == raiz / "AGENTS.md"


@pytest.mark.parametrize("ruta", ["..", "../otro.txt", "app/../../x", "/etc/passwd", "C:/Windows"])
def test_ruta_segura_rechaza_fuera_del_proyecto(raiz, ruta):
    with pytest.raises(ToolError, match="está fuera del proyecto"):
        _ruta_segura(ruta)


@pytest.mark.parametrize(
    "ruta", [".env", "data", "data/cafedmc.db", ".git", "app/__pycache__", "./data/../.env"]
)
def test_ruta_segura_rechaza_protegidos(raiz, ruta):
    with pytest.raises(ToolError, match="carpeta o archivo protegido"):
        _ruta_segura(ruta)


# --- listar_archivos ---------------------------------------------------------------


def test_listar_raiz_ordenada_con_carpetas_y_sin_protegidos(raiz):
    assert listar_archivos() == ["AGENTS.md", "app/", "grande.txt", "imagen.bin"]


def test_listar_subcarpeta_oculta_pycache(raiz):
    assert listar_archivos("app") == ["main.py"]


def test_listar_carpeta_inexistente_o_archivo(raiz):
    with pytest.raises(ToolError, match="no es una carpeta"):
        listar_archivos("no_existe")
    with pytest.raises(ToolError, match="no es una carpeta"):
        listar_archivos("AGENTS.md")


def test_listar_protegida_o_fuera(raiz):
    with pytest.raises(ToolError, match="protegido"):
        listar_archivos("data")
    with pytest.raises(ToolError, match="fuera del proyecto"):
        listar_archivos("..")


# --- leer_archivo ------------------------------------------------------------------


def test_leer_texto_utf8(raiz):
    assert leer_archivo("app/main.py") == "print('hola café')\n"


def test_leer_protegido_no_devuelve_contenido(raiz):
    for ruta in (".env", "data/cafedmc.db"):
        with pytest.raises(ToolError, match="protegido"):
            leer_archivo(ruta)


def test_leer_inexistente_carpeta_grande_y_binario(raiz):
    with pytest.raises(ToolError, match="no existe"):
        leer_archivo("nada.txt")
    with pytest.raises(ToolError, match="no es un archivo"):
        leer_archivo("app")
    with pytest.raises(ToolError, match="demasiado grande"):
        leer_archivo("grande.txt")
    with pytest.raises(ToolError, match="UTF-8"):
        leer_archivo("imagen.bin")


# --- Por el protocolo MCP (cliente en memoria) ----------------------------------------


def _por_protocolo(llamadas):
    """Conecta un cliente MCP al servidor y devuelve (herramientas, resultados)."""

    async def correr():
        async with Client(fs_server.mcp) as cliente:
            herramientas = await cliente.list_tools()
            resultados = [await cliente.call_tool(n, args) for n, args in llamadas]
            return herramientas, resultados

    return anyio.run(correr)


def test_protocolo_expone_las_dos_herramientas_documentadas(raiz):
    herramientas, _ = _por_protocolo([])
    por_nombre = {h.name: h for h in herramientas.tools}
    assert set(por_nombre) == {"listar_archivos", "leer_archivo"}
    assert all(h.description for h in por_nombre.values())


def test_protocolo_llamadas_validas_y_denegadas(raiz):
    _, (listar, leer, env) = _por_protocolo(
        [
            ("listar_archivos", {"carpeta": "."}),
            ("leer_archivo", {"ruta": "AGENTS.md"}),
            ("leer_archivo", {"ruta": ".env"}),
        ]
    )
    assert not listar.is_error
    assert listar.structured_content == {"result": listar_archivos()}
    assert not leer.is_error
    assert leer.content[0].text == "# Reglas\n"
    assert env.is_error
    assert "Acceso denegado" in env.content[0].text
    assert "SECRETO" not in env.content[0].text
