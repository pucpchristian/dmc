"""Pruebas del servidor MCP de base de datos: solo lectura, columnas ocultas y enmascaramiento."""
import json
import sqlite3

import httpx
import pytest
from mcp import Client
from mcp.server.mcpserver.exceptions import ToolError

from mcp_servers import db_server


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def mcp_db(db, tmp_path, monkeypatch):
    monkeypatch.setattr(db_server, "DB", db)
    monkeypatch.setattr(db_server, "AUDIT", tmp_path / "auditoria.jsonl")
    return db


@pytest.mark.anyio
async def test_mcp_lista_tablas_sin_las_protegidas(mcp_db):
    async with Client(db_server.mcp) as client:
        result = await client.call_tool("list_tables", {})
    tables = [block.text for block in result.content]
    assert "workers" in tables and "audit_logs" in tables
    assert "encryption_keys" not in tables and "arco_otps" not in tables


@pytest.mark.anyio
@pytest.mark.parametrize("sql", [
    "DELETE FROM workers",
    "SELECT * FROM workers; DROP TABLE workers",
    "WITH w AS (SELECT id FROM workers) DELETE FROM workers",
    "SELECT key_material FROM encryption_keys",
    "SELECT * FROM arco_otps",
])
async def test_mcp_bloquea_escrituras_y_tablas_de_claves(mcp_db, sql):
    async with Client(db_server.mcp) as client:
        result = await client.call_tool("sql_query", {"sql": sql})
    assert result.is_error
    with sqlite3.connect(mcp_db) as con:
        assert con.execute("SELECT COUNT(*) FROM workers").fetchone()[0] == 5


def test_sql_query_oculta_vector_facial_y_enmascara_datos_personales(mcp_db):
    [row] = db_server.sql_query("SELECT * FROM workers WHERE id = 1")
    assert row["reference_embedding"] is None
    assert row["document_number"] == "*****001"
    assert row["email"] == "a***@example.com"
    assert row["full_name"] == "Ana Sintética Ruiz"


def test_sql_query_oculta_hash_del_pin(mcp_db):
    [row] = db_server.sql_query("SELECT pin_hash, pin_salt, full_name FROM supervisors WHERE id = 1")
    assert row == {"pin_hash": None, "pin_salt": None, "full_name": "Supervisor Sintético Uno"}


def test_consulta_demasiado_larga_se_interrumpe(mcp_db):
    sql = "SELECT count(*) FROM " + ", ".join(f"audit_logs {alias}" for alias in "abcdefghij")
    with pytest.raises(ToolError, match="interrupted"):
        db_server.sql_query(sql)
    assert "interrupted" in json.loads(db_server.AUDIT.read_text(encoding="utf-8"))["resultado"]


def test_resumen_de_geocerca_por_sede(mcp_db):
    summary = {r["site"]: r for r in db_server.geofence_summary(days=7)}
    assert summary["Garita Norte Sintética"]["outside"] == 1
    assert summary["Garita Norte Sintética"]["uncertain"] == 1
    assert summary["Sede Central Sintética"]["outside_pct"] == 0


def test_intentos_de_fraude_por_tipo(mcp_db):
    tipos = {r["event_type"]: r["attempts"] for r in db_server.fraud_attempts(days=30)}
    assert tipos == {"FAKE_LOCATION_DETECTED": 1, "LIVENESS_FAILED": 1}


def test_revocar_consentimiento_llama_api_con_token_y_audita(mcp_db, monkeypatch):
    def post(url, *, json, headers, timeout):
        assert url == f"{db_server.API}/api/workers/3/consent-revocation"
        assert json == {"reason": "Solicitud verbal del trabajador"}
        assert headers["Authorization"].startswith("Bearer ")
        return httpx.Response(200, json={"id": 3, "consent_status": "REVOKED"})

    monkeypatch.setattr(db_server.httpx, "post", post)
    assert db_server.revoke_consent(3, "Solicitud verbal del trabajador")["consent_status"] == "REVOKED"
    assert json.loads(db_server.AUDIT.read_text(encoding="utf-8"))["resultado"] == "HTTP 200"


def test_revocar_consentimiento_exige_motivo(mcp_db, monkeypatch):
    monkeypatch.setattr(db_server.httpx, "post", lambda *a, **kw: pytest.fail("No debe llamar a la API"))
    with pytest.raises(ToolError, match="10 caracteres"):
        db_server.revoke_consent(3, "corto")


def test_revocar_consentimiento_sin_api(mcp_db, monkeypatch):
    def post(*args, **kwargs):
        raise httpx.ConnectError("sin conexión")

    monkeypatch.setattr(db_server.httpx, "post", post)
    with pytest.raises(ToolError, match="no responde"):
        db_server.revoke_consent(3, "Solicitud verbal del trabajador")
