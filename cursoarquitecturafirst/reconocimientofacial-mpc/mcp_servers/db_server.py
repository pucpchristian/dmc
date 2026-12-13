"""Servidor MCP de BASE DE DATOS para el Módulo de Asistencia (SQLite).

Capas de seguridad:
  1. Conexión en SOLO LECTURA (mode=ro): SQLite rechaza cualquier escritura.
  2. Autorizador de SQLite: solo permite leer; bloquea las tablas de claves y OTP y devuelve
     NULL en columnas sensibles (vector facial, hashes de PIN, sal del tenant).
  3. Una sola sentencia SELECT/WITH, máximo 50 filas y 2 s de ejecución.
  4. Correos y DNI se enmascaran en las respuestas (PRINCIPIO-007.4).
  5. Las escrituras pasan por la API (reglas de negocio en un solo lugar).
  6. Auditoría: cada llamada queda en logs/auditoria_mcp.jsonl.
"""
import json
import logging
import os
import re
import sqlite3
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # para firmar el token de la API con app.security
from app.security import SCOPE_ADMIN, sign_token

DB = Path(os.environ.get("FACIAL_DB", ROOT / "data" / "asistencia.db"))
API = os.environ.get("FACIAL_API", "http://127.0.0.1:8000")
AUDIT = ROOT / "logs" / "auditoria_mcp.jsonl"
MAX_ROWS = 50
MAX_QUERY_SECONDS = 2
BLOCKED_TABLES = {"encryption_keys", "arco_otps"}
HIDDEN_COLUMNS = {"reference_embedding", "pin_hash", "pin_salt", "salt", "key_material", "otp_hash"}
FRAUD_EVENTS = ("FAKE_LOCATION_DETECTED", "ROOT_DETECTED", "JAILBREAK_DETECTED", "LIVENESS_FAILED",
                "BIOMETRIC_INCONSISTENCY", "DEVICE_UNAUTHORIZED", "UNTRUSTWORTHY_TIME")

logging.basicConfig(level=logging.INFO)  # stderr; nunca print()
mcp = MCPServer("asistencia-db", instructions="Consulta la base del Módulo de Asistencia en solo lectura.")

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


def _authorizer(action, arg1, arg2, *_):
    if action == sqlite3.SQLITE_READ:
        if arg1 in BLOCKED_TABLES:
            return sqlite3.SQLITE_DENY
        if arg2 in HIDDEN_COLUMNS:
            return sqlite3.SQLITE_IGNORE  # la columna se lee como NULL
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def _audit(tool: str, arguments: dict, result: str) -> None:
    AUDIT.parent.mkdir(exist_ok=True)
    with AUDIT.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"fecha": datetime.now().isoformat(timespec="seconds"), "herramienta": tool,
                            "entrada": arguments, "resultado": result}, ensure_ascii=False) + "\n")


def _connect() -> sqlite3.Connection:
    if not DB.exists():
        raise ToolError(f"No existe {DB}. Ejecuta: poetry run python scripts/create_db.py")
    con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    con.set_authorizer(_authorizer)
    return con


def _mask(value):
    if not isinstance(value, str):
        return value
    value = re.sub(r"^([^@\s])[^@\s]*(@.+)$", r"\1***\2", value)
    return re.sub(r"^\d{5}(\d{3})$", r"*****\1", value)


@mcp.resource("esquema://asistencia", mime_type="text/plain")
def schema() -> str:
    """Esquema SQL completo de la base del Módulo de Asistencia."""
    return (ROOT / "db" / "schema.sql").read_text(encoding="utf-8")


@mcp.tool()
def list_tables() -> list[str]:
    """Lista las tablas de la base de datos que el agente puede consultar."""
    with _connect() as con:
        rows = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                           " ORDER BY name").fetchall()
    _audit("list_tables", {}, "ok")
    return [r["name"] for r in rows if r["name"] not in BLOCKED_TABLES]


@mcp.tool()
def describe_table(table: str) -> list[dict]:
    """Devuelve las columnas (nombre, tipo, si es obligatoria) de una tabla."""
    if table not in list_tables():
        raise ToolError(f"La tabla '{table}' no existe o está protegida")
    con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    columns = con.execute(f"PRAGMA table_info({table})").fetchall()  # nombre ya validado
    con.close()
    _audit("describe_table", {"table": table}, "ok")
    return [{"column": c[1], "type": c[2], "required": bool(c[3])} for c in columns]


@mcp.tool()
def sql_query(sql: str) -> list[dict]:
    """Ejecuta un SELECT y devuelve hasta 50 filas con correos y DNI enmascarados."""
    clean = sql.strip().rstrip(";")
    if ";" in clean:
        _audit("sql_query", {"sql": sql}, "bloqueado: varias sentencias")
        raise ToolError("Solo se permite una sentencia por consulta")
    if not clean.lower().startswith(("select", "with")):
        _audit("sql_query", {"sql": sql}, "bloqueado: no es SELECT")
        raise ToolError("Solo se permiten consultas SELECT")
    try:
        with _connect() as con:
            deadline = time.monotonic() + MAX_QUERY_SECONDS
            con.set_progress_handler(lambda: time.monotonic() >= deadline, 1000)
            rows = con.execute(clean).fetchmany(MAX_ROWS)
    except sqlite3.DatabaseError as e:
        _audit("sql_query", {"sql": sql}, f"error: {e}")
        raise ToolError(f"La base rechazó la consulta: {e}") from e
    _audit("sql_query", {"sql": sql}, f"ok: {len(rows)} filas")
    return [{k: _mask(v) for k, v in dict(r).items()} for r in rows]


@mcp.tool()
def geofence_summary(days: int = 7) -> list[dict]:
    """Resume por sede las marcaciones dentro, fuera e inciertas de los últimos días (KPI < 1 % fuera)."""
    days = max(1, min(days, 90))
    since = (datetime.now(UTC) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    with _connect() as con:
        rows = con.execute(
            """SELECT s.name AS site, COUNT(*) AS total,
                      SUM(a.geofence_status = 'INSIDE_GEOFENCE') AS inside,
                      SUM(a.geofence_status = 'OUTSIDE_GEOFENCE') AS outside,
                      SUM(a.geofence_status = 'UNCERTAIN_GEOLOCATION') AS uncertain,
                      ROUND(100.0 * SUM(a.geofence_status = 'OUTSIDE_GEOFENCE') / COUNT(*), 2) AS outside_pct
               FROM attendance_events a JOIN sites s ON s.id = a.site_id
               WHERE a.ntp_timestamp >= ?
               GROUP BY s.id, s.name ORDER BY outside_pct DESC, s.name LIMIT ?""",
            (since, MAX_ROWS)).fetchall()
    _audit("geofence_summary", {"days": days}, f"ok: {len(rows)} filas")
    return [dict(r) for r in rows]


@mcp.tool()
def fraud_attempts(days: int = 30) -> list[dict]:
    """Cuenta los intentos bloqueados por tipo de fraude en el log de auditoría (anti-fraude ≥ 99 %)."""
    days = max(1, min(days, 365))
    since = (datetime.now(UTC) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    placeholders = ",".join("?" * len(FRAUD_EVENTS))
    with _connect() as con:
        rows = con.execute(
            f"SELECT event_type, COUNT(*) AS attempts, COUNT(DISTINCT worker_hash) AS workers"
            f" FROM audit_logs WHERE event_type IN ({placeholders}) AND utc_timestamp >= ?"
            f" GROUP BY event_type ORDER BY attempts DESC, event_type", (*FRAUD_EVENTS, since)).fetchall()
    _audit("fraud_attempts", {"days": days}, f"ok: {len(rows)} filas")
    return [dict(r) for r in rows]


@mcp.tool()
def revoke_consent(worker_id: int, reason: str) -> dict:
    """Revoca el consentimiento biométrico de un trabajador vía API (RN-036). El motivo lo da el usuario."""
    arguments = {"worker_id": worker_id, "reason": reason}
    if len(reason.strip()) < 10:
        _audit("revoke_consent", arguments, "bloqueado: motivo demasiado corto")
        raise ToolError("El motivo debe tener al menos 10 caracteres")
    token = sign_token("agente-mcp", SCOPE_ADMIN, ttl=timedelta(minutes=5))
    try:
        r = httpx.post(f"{API}/api/workers/{worker_id}/consent-revocation", json={"reason": reason},
                       headers={"Authorization": f"Bearer {token}"}, timeout=10)
    except httpx.HTTPError as e:
        _audit("revoke_consent", arguments, "error: API no disponible")
        raise ToolError(f"La API no responde en {API}. ¿Está corriendo uvicorn?") from e
    _audit("revoke_consent", arguments, f"HTTP {r.status_code}")
    if r.status_code != 200:
        raise ToolError(f"La API rechazó la revocación ({r.status_code}): {r.json().get('detail')}")
    return r.json()


@mcp.prompt()
def analyze_attendance(focus: str = "marcaciones fuera de geocerca") -> str:
    """Plantilla para que el agente analice la asistencia con las herramientas de este servidor."""
    return (
        f"Analiza la asistencia del Módulo Omnicanal con enfoque en: {focus}.\n"
        "1. Lee el recurso esquema://asistencia para entender las tablas.\n"
        "2. Usa geofence_summary y fraud_attempts; si necesitas más detalle, sql_query (solo SELECT).\n"
        "3. Responde con una tabla breve y 3 conclusiones operativas. No muestres datos personales."
    )


if __name__ == "__main__":
    mcp.run()
