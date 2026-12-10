"""Verifica con EXPLAIN QUERY PLAN que las consultas filtradas usan índices (sin SCAN).

Si alguien vuelve al patrón "(? IS NULL OR col = ?)" o borra un índice del esquema,
estas pruebas fallan.
"""

import sqlite3
from pathlib import Path

import pytest

from app.catalogo import SQL_PRODUCTO_POR_ID, SQL_PRODUCTOS_ACTIVOS_POR_CATEGORIA
from app.pedidos import SQL_CLIENTE_POR_EMAIL, SQL_IDS_PEDIDOS
from scripts.crear_db import crear_db


@pytest.fixture
def conn(tmp_path: Path):
    c = sqlite3.connect(crear_db(tmp_path / "prueba.db"))
    yield c
    c.close()


def _plan(conn: sqlite3.Connection, sql: str, parametros: tuple) -> str:
    return "\n".join(fila[3] for fila in conn.execute("EXPLAIN QUERY PLAN " + sql, parametros))


@pytest.mark.parametrize(
    ("nombre", "sql", "parametros", "indice"),
    [
        ("productos por categoría", SQL_PRODUCTOS_ACTIVOS_POR_CATEGORIA, (1,),
         "ix_productos_categoria"),
        ("producto por id", SQL_PRODUCTO_POR_ID, (1,), "INTEGER PRIMARY KEY"),
        ("pedidos por estado", SQL_IDS_PEDIDOS[(True, False)], ("pagado",),
         "ix_pedidos_estado"),
        ("pedidos por cliente", SQL_IDS_PEDIDOS[(False, True)], (1,), "ix_pedidos_cliente"),
        ("pedidos por estado y cliente", SQL_IDS_PEDIDOS[(True, True)], ("pagado", 1),
         "INDEX"),
        ("cliente por email", SQL_CLIENTE_POR_EMAIL, ("ana@ejemplo.com",),
         "sqlite_autoindex_clientes"),
    ],
)
def test_consulta_filtrada_usa_indice(conn, nombre, sql, parametros, indice) -> None:
    plan = _plan(conn, sql, parametros)
    assert "SCAN" not in plan, f"{nombre} recorre toda la tabla:\n{plan}"
    assert indice in plan, f"{nombre} no usa {indice}:\n{plan}"
