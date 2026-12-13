"""Pruebas de las restricciones de rutas del servidor MCP de archivos."""
import pytest
from mcp.server.mcpserver.exceptions import ToolError

from mcp_servers import fs_server
from mcp_servers.fs_server import ROOT, _safe_path


@pytest.mark.parametrize("ruta", ["../x", "docs/../../x", str(ROOT / "archivo.py"), ".env", ".git/config",
                                  "data/asistencia.db", "data/.token_secret", "logs/auditoria_mcp.jsonl"])
def test_ruta_segura_bloquea_rutas_no_permitidas(ruta):
    with pytest.raises(ToolError, match="Acceso denegado"):
        _safe_path(ruta)


def test_leer_archivo_permitido():
    assert "Módulo" in fs_server.read_file("AGENTS.md")


def test_buscar_regla_de_negocio():
    regla = fs_server.find_rule("RN-017-A")
    assert regla.startswith("**RN-017-A**") and "0.01 m" in regla
    with pytest.raises(ToolError, match="formato"):
        fs_server.find_rule("cualquier cosa")


def test_guardar_nota_crea_sin_sobrescribir(tmp_path, monkeypatch):
    monkeypatch.setattr(fs_server, "ROOT", tmp_path)
    assert fs_server.save_note("nota-1", "á" * 5000) == "docs/notas/nota-1.md"
    with pytest.raises(ToolError, match="ya existe"):
        fs_server.save_note("nota-1", "otro texto")
    assert (tmp_path / "docs" / "notas" / "nota-1.md").read_text(encoding="utf-8") == "á" * 5000


@pytest.mark.parametrize("nombre", ["../x", "a/b", ".env", "Mayuscula", "", "a" * 41])
def test_guardar_nota_rechaza_nombres_invalidos(tmp_path, monkeypatch, nombre):
    monkeypatch.setattr(fs_server, "ROOT", tmp_path)
    with pytest.raises(ToolError, match="Nombre inválido"):
        fs_server.save_note(nombre, "texto")
    assert not (tmp_path / "docs").exists()


def test_guardar_nota_rechaza_texto_largo(tmp_path, monkeypatch):
    monkeypatch.setattr(fs_server, "ROOT", tmp_path)
    with pytest.raises(ToolError, match="5000 caracteres"):
        fs_server.save_note("nota", "a" * 5001)
