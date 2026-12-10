"""Crea la base SQLite de CaféDMC desde db/schema.sql y carga datos de prueba.

Uso:
    poetry run python scripts/crear_db.py            (crea si no existe)
    poetry run python scripts/crear_db.py --reset    (borra y vuelve a crear)
    poetry run python scripts/crear_db.py --db ruta/otra.db

Los datos de prueba solo se cargan cuando la base es nueva.
Dinero en céntimos (INTEGER): 1050 = S/ 10.50.
"""

import argparse
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCHEMA = RAIZ / "db" / "schema.sql"
DB_POR_DEFECTO = RAIZ / "data" / "cafedmc.db"

CATEGORIAS = ["Café", "Bebidas frías", "Pastelería"]
PRODUCTOS = [  # (nombre, categoría, precio en céntimos, stock)
    ("Espresso", "Café", 700, 100),
    ("Americano", "Café", 800, 100),
    ("Capuchino", "Café", 1050, 80),
    ("Latte", "Café", 1100, 80),
    ("Frappé de vainilla", "Bebidas frías", 1400, 40),
    ("Limonada", "Bebidas frías", 900, 60),
    ("Croissant", "Pastelería", 650, 30),
    ("Torta de chocolate", "Pastelería", 1200, 20),
]
CLIENTES = [  # (nombre, email); el email es opcional
    ("Ana Torres", "ana@ejemplo.com"),
    ("Luis Ríos", "luis@ejemplo.com"),
    ("María Paz", "maria@ejemplo.com"),
    ("Carlos (mostrador)", None),
]
PEDIDOS = [  # (nombre cliente, estado, [(producto, cantidad)])
    ("Ana Torres", "entregado", [("Capuchino", 2), ("Croissant", 2)]),
    ("Luis Ríos", "en_preparacion", [("Americano", 1), ("Torta de chocolate", 1)]),
    ("María Paz", "pendiente", [("Latte", 1)]),
    ("Ana Torres", "entregado", [("Espresso", 3)]),
    ("Carlos (mostrador)", "cancelado", [("Limonada", 2)]),
]

# Nombres de tabla fijos: SQLite no permite parametrizar identificadores,
# por eso cada consulta se escribe completa en lugar de usar f-strings.
CONTEOS = {
    "categorias": "SELECT COUNT(*) FROM categorias",
    "productos": "SELECT COUNT(*) FROM productos",
    "clientes": "SELECT COUNT(*) FROM clientes",
    "pedidos": "SELECT COUNT(*) FROM pedidos",
    "items_pedido": "SELECT COUNT(*) FROM items_pedido",
}


def cargar_datos(con: sqlite3.Connection) -> None:
    """Inserta los datos de prueba. Los pedidos no cancelados descuentan stock."""
    cur = con.cursor()
    cur.executemany(
        "INSERT INTO categorias (nombre) VALUES (?)", [(c,) for c in CATEGORIAS]
    )
    cat = {nombre: i for i, nombre in cur.execute("SELECT id, nombre FROM categorias")}

    cur.executemany(
        "INSERT INTO productos (nombre, categoria_id, precio, stock) VALUES (?, ?, ?, ?)",
        [(n, cat[c], p, s) for n, c, p, s in PRODUCTOS],
    )
    cur.executemany("INSERT INTO clientes (nombre, email) VALUES (?, ?)", CLIENTES)

    prod = {n: (i, p) for i, n, p in cur.execute("SELECT id, nombre, precio FROM productos")}
    cli = {n: i for i, n in cur.execute("SELECT id, nombre FROM clientes")}

    for cliente, estado, items in PEDIDOS:
        total = sum(prod[n][1] * q for n, q in items)
        cur.execute(
            "INSERT INTO pedidos (cliente_id, estado, total) VALUES (?, ?, ?)",
            (cli[cliente], estado, total),
        )
        pedido_id = cur.lastrowid
        cur.executemany(
            "INSERT INTO items_pedido (pedido_id, producto_id, cantidad, precio_unitario)"
            " VALUES (?, ?, ?, ?)",
            [(pedido_id, prod[n][0], q, prod[n][1]) for n, q in items],
        )
        if estado != "cancelado":
            cur.executemany(
                "UPDATE productos SET stock = stock - ? WHERE id = ?",
                [(q, prod[n][0]) for n, q in items],
            )


def crear_db(db: Path = DB_POR_DEFECTO, reset: bool = False) -> Path:
    """Crea la base (y la carga si es nueva). Con reset, la borra antes."""
    db.parent.mkdir(parents=True, exist_ok=True)
    if reset and db.exists():
        db.unlink()
    nueva = not db.exists()

    con = sqlite3.connect(db)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        if nueva:
            with con:  # una sola transacción: si algo falla, no queda nada a medias
                cargar_datos(con)
    finally:
        con.close()
    return db


def resumen(db: Path) -> dict[str, int]:
    """Devuelve la cantidad de filas de cada tabla."""
    con = sqlite3.connect(db)
    try:
        return {tabla: con.execute(sql).fetchone()[0] for tabla, sql in CONTEOS.items()}
    finally:
        con.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Crea la base SQLite de CaféDMC.")
    parser.add_argument("--db", type=Path, default=DB_POR_DEFECTO,
                        help="Ruta del archivo SQLite (por defecto: data/cafedmc.db)")
    parser.add_argument("--reset", action="store_true",
                        help="Borra la base existente y la vuelve a crear con datos de prueba")
    args = parser.parse_args()

    ruta = crear_db(args.db, reset=args.reset)
    for tabla, filas in resumen(ruta).items():
        print(f"{tabla:<15} {filas:>3} filas")
    print(f"Base lista en {ruta}")


if __name__ == "__main__":
    main()
