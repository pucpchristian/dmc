"""Acceso a SQLite compartido por todos los contextos (maestros, asistencia y cumplimiento)."""
import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends

ROOT = Path(__file__).resolve().parent.parent


def db_path() -> Path:
    """La ruta se puede cambiar con la variable FACIAL_DB (las pruebas usan una base temporal)."""
    return Path(os.environ.get("FACIAL_DB", ROOT / "data" / "asistencia.db"))


def connect(path: Path | None = None) -> sqlite3.Connection:
    """Abre una conexión con filas tipo diccionario y claves foráneas activas."""
    con = sqlite3.connect(path or db_path())
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def get_connection() -> Iterator[sqlite3.Connection]:
    """Dependencia de FastAPI: abre una conexión por petición y la cierra al final."""
    con = connect()
    try:
        yield con
    finally:
        con.close()


# Tipo reutilizable para inyectar la conexión en los endpoints
Connection = Annotated[sqlite3.Connection, Depends(get_connection)]
