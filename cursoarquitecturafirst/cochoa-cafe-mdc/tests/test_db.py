import sqlite3
from pathlib import Path

import pytest

from app.db import conectar, obtener_conexion, ruta_db
from scripts.crear_db import crear_db


@pytest.fixture
def db_prueba(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    ruta = crear_db(tmp_path / "prueba.db")
    monkeypatch.setenv("CAFEDMC_DB", str(ruta))
    return ruta


def test_ruta_db_usa_variable_de_entorno(db_prueba: Path) -> None:
    assert ruta_db() == db_prueba


def test_conectar_activa_claves_foraneas(db_prueba: Path) -> None:
    conn = conectar()
    try:
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO pedidos (cliente_id, total) VALUES (?, ?)", (9999, 0)
            )
    finally:
        conn.close()


def test_conectar_devuelve_filas_por_nombre(db_prueba: Path) -> None:
    conn = conectar()
    try:
        fila = conn.execute(
            "SELECT nombre, precio FROM productos WHERE nombre = ?", ("Latte",)
        ).fetchone()
        assert fila["precio"] == 1100
    finally:
        conn.close()


def test_conectar_falla_si_no_existe_la_base(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="crear_db.py"):
        conectar(tmp_path / "no_existe.db")


def test_obtener_conexion_cierra_al_terminar(db_prueba: Path) -> None:
    gen = obtener_conexion()
    conn = next(gen)
    gen.close()
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")
