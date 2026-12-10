"""Contexto Catálogo: categorías, productos y stock.

Capas (ver docs/arquitectura.md, nivel 3):
- Repositorio: SQL parametrizado sobre las tablas de Catálogo.
- Servicio:    reglas de stock; es la única puerta para que Pedidos toque el stock.
- Router:      endpoints HTTP de solo lectura.

Las funciones de servicio NO hacen commit: quien las llama (p. ej. el servicio de
Pedidos) decide la transacción, para que pedido y stock se guarden juntos o nada.
"""

import sqlite3
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.db import Conexion
from app.modelos import Categoria, Producto

# ============================================================
# Errores del contexto
# ============================================================


class ProductoNoEncontrado(Exception):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"El producto {producto_id} no existe")
        self.producto_id = producto_id


class ProductoInactivo(Exception):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"El producto {producto_id} no está disponible")
        self.producto_id = producto_id


class StockInsuficiente(Exception):
    def __init__(self, producto_id: int, pedido: int, disponible: int) -> None:
        super().__init__(
            f"Stock insuficiente para el producto {producto_id}: "
            f"pedido {pedido}, disponible {disponible}"
        )
        self.producto_id = producto_id
        self.pedido = pedido
        self.disponible = disponible


# ============================================================
# Repositorio
# ============================================================

# Cada consulta es un texto fijo y completo (sin concatenar, regla de AGENTS.md).
# Los filtros opcionales usan una consulta distinta por caso, en vez de
# "(? IS NULL OR col = ?)", porque ese patrón impide usar el índice (SCAN).
SQL_PRODUCTOS_ACTIVOS = """
    SELECT p.id, p.categoria_id, c.nombre AS categoria, p.nombre, p.precio, p.stock, p.activo
    FROM productos p JOIN categorias c ON c.id = p.categoria_id
    WHERE p.activo = 1
    ORDER BY c.nombre, p.nombre
"""
SQL_PRODUCTOS_ACTIVOS_POR_CATEGORIA = """
    SELECT p.id, p.categoria_id, c.nombre AS categoria, p.nombre, p.precio, p.stock, p.activo
    FROM productos p JOIN categorias c ON c.id = p.categoria_id
    WHERE p.activo = 1 AND p.categoria_id = ?
    ORDER BY c.nombre, p.nombre
"""
SQL_PRODUCTO_POR_ID = """
    SELECT p.id, p.categoria_id, c.nombre AS categoria, p.nombre, p.precio, p.stock, p.activo
    FROM productos p JOIN categorias c ON c.id = p.categoria_id
    WHERE p.id = ?
"""


def listar_categorias(conn: sqlite3.Connection) -> list[Categoria]:
    filas = conn.execute("SELECT id, nombre FROM categorias ORDER BY nombre")
    return [Categoria(**dict(f)) for f in filas]


def listar_productos(
    conn: sqlite3.Connection, categoria_id: int | None = None
) -> list[Producto]:
    """Productos activos, opcionalmente filtrados por categoría."""
    if categoria_id is None:
        filas = conn.execute(SQL_PRODUCTOS_ACTIVOS)
    else:
        filas = conn.execute(SQL_PRODUCTOS_ACTIVOS_POR_CATEGORIA, (categoria_id,))
    return [Producto(**dict(f)) for f in filas]


def obtener_producto(conn: sqlite3.Connection, producto_id: int) -> Producto:
    fila = conn.execute(SQL_PRODUCTO_POR_ID, (producto_id,)).fetchone()
    if fila is None:
        raise ProductoNoEncontrado(producto_id)
    return Producto(**dict(fila))


# ============================================================
# Servicio (usado por el contexto Pedidos)
# ============================================================


def descontar_stock(conn: sqlite3.Connection, items: list[tuple[int, int]]) -> dict[int, int]:
    """Descuenta stock de (producto_id, cantidad) y devuelve {producto_id: precio}.

    Falla con ProductoNoEncontrado, ProductoInactivo o StockInsuficiente.
    No hace commit: si falla, quien llama debe deshacer la transacción.
    """
    precios: dict[int, int] = {}
    for producto_id, cantidad in items:
        producto = obtener_producto(conn, producto_id)
        if not producto.activo:
            raise ProductoInactivo(producto_id)
        # El WHERE stock >= ? evita vender lo que no hay, incluso con peticiones simultáneas.
        cursor = conn.execute(
            "UPDATE productos SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (cantidad, producto_id, cantidad),
        )
        if cursor.rowcount == 0:
            raise StockInsuficiente(producto_id, cantidad, producto.stock)
        precios[producto_id] = producto.precio
    return precios


def reponer_stock(conn: sqlite3.Connection, items: list[tuple[int, int]]) -> None:
    """Devuelve al stock (producto_id, cantidad); se usa al cancelar un pedido."""
    conn.executemany(
        "UPDATE productos SET stock = stock + ? WHERE id = ?",
        [(cantidad, producto_id) for producto_id, cantidad in items],
    )


# ============================================================
# Router
# ============================================================

router = APIRouter(tags=["catálogo"])


@router.get("/categorias", response_model=list[Categoria])
def get_categorias(conn: Conexion) -> list[Categoria]:
    return listar_categorias(conn)


@router.get("/productos", response_model=list[Producto])
def get_productos(
    conn: Conexion,
    categoria_id: Annotated[int | None, Query(gt=0)] = None,
) -> list[Producto]:
    return listar_productos(conn, categoria_id)


@router.get("/productos/{producto_id}", response_model=Producto)
def get_producto(producto_id: int, conn: Conexion) -> Producto:
    try:
        return obtener_producto(conn, producto_id)
    except ProductoNoEncontrado as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
