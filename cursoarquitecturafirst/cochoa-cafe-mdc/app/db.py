"""Conexión a la base SQLite de CaféDMC.

Único punto donde la aplicación abre conexiones (ver docs/arquitectura.md, nivel 3).
Los repositorios de cada contexto reciben la conexión; no la crean.

La ruta se toma de la variable de entorno CAFEDMC_DB o, si no existe,
de data/cafedmc.db (la que genera scripts/crear_db.py).
"""

import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends

RAIZ = Path(__file__).resolve().parent.parent
DB_POR_DEFECTO = RAIZ / "data" / "cafedmc.db"


def ruta_db() -> Path:
    """Devuelve la ruta de la base: CAFEDMC_DB o la ruta por defecto."""
    return Path(os.environ.get("CAFEDMC_DB", DB_POR_DEFECTO))


def conectar(ruta: Path | None = None) -> sqlite3.Connection:
    """Abre una conexión lista para usar.

    - Activa las claves foráneas (SQLite no lo hace por defecto).
    - Devuelve filas como sqlite3.Row: se accede por nombre, fila["precio"].
    - check_same_thread=False porque FastAPI puede abrir la conexión en un hilo
      y usarla en otro dentro de la misma petición; cada petición usa la suya.
    """
    ruta = ruta or ruta_db()
    if not ruta.exists():
        raise FileNotFoundError(
            f"No existe la base {ruta}. "
            "Créala con: poetry run python scripts/crear_db.py"
        )
    conn = sqlite3.connect(ruta, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def obtener_conexion() -> Iterator[sqlite3.Connection]:
    """Dependencia para FastAPI: una conexión por petición, cerrada al terminar.

    Uso en un router: con el tipo Conexion (abajo).
    """
    conn = conectar()
    try:
        yield conn
    finally:
        conn.close()


# Tipo para los endpoints:  def get_x(conn: Conexion) -> ...
Conexion = Annotated[sqlite3.Connection, Depends(obtener_conexion)]
