"""Contexto Catálogo: categorías, productos y stock.

Se ejecuta como servicio independiente (app/catalogo_main.py, puerto 8001; ADR-0003).

Capas (ver docs/arquitectura.md, nivel 3):
- Repositorio: SQL parametrizado sobre las tablas de Catálogo.
- Servicio:    reglas de stock (descontar_stock / reponer_stock, sin commit).
- Routers:     `router` (menú, lectura) y `router_stock` (API interna de stock que
               usa el servicio Pedidos por HTTP; cada llamada es UNA transacción).

Idempotencia: cada movimiento de stock lleva una clave (cabecera Idempotency-Key) y se
registra en movimientos_stock dentro de la misma transacción que cambia el stock. Repetir
la clave devuelve el resultado guardado sin volver a tocar el stock.
"""

import json
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query, status

from app.db import Conexion
from app.modelos import Categoria, MovimientoStock, PreciosDescontados, Producto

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


class ClaveReutilizada(Exception):
    def __init__(self, clave: str) -> None:
        super().__init__(f"La clave {clave} ya se usó con otro contenido")


class OperacionRevertida(Exception):
    def __init__(self, clave: str) -> None:
        super().__init__(f"La operación {clave} fue revertida y no puede aplicarse")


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


# ============================================================
# Servicio idempotente (lo usa la API interna de stock)
# ============================================================

_SQL_MOVIMIENTO = (
    "SELECT tipo, huella, items, precios, revertido FROM movimientos_stock WHERE clave = ?"
)
_SQL_REGISTRAR = (
    "INSERT INTO movimientos_stock (clave, tipo, huella, items, precios) VALUES (?, ?, ?, ?, ?)"
)


def _huella(tipo: str, items: list[tuple[int, int]]) -> str:
    return json.dumps([tipo, sorted(items)])


def _movimiento(conn: sqlite3.Connection, clave: str) -> sqlite3.Row | None:
    return conn.execute(_SQL_MOVIMIENTO, (clave,)).fetchone()


def descontar_idempotente(
    conn: sqlite3.Connection, clave: str, items: list[tuple[int, int]]
) -> dict[int, int]:
    """Descuenta una sola vez por clave y devuelve {producto_id: precio}.

    Un rechazo (sin stock, inactivo, inexistente) no consume la clave: el reintento
    vuelve a evaluar. Si la clave fue revertida antes de llegar, se rechaza.
    """
    huella = _huella("descontar", items)
    previo = _movimiento(conn, clave)
    if previo is not None:
        if previo["tipo"] == "revertir_previo" or previo["revertido"]:
            raise OperacionRevertida(clave)  # ese descuento ya se compensó: no revivirlo
        if previo["huella"] != huella:
            raise ClaveReutilizada(clave)
        return {int(k): v for k, v in json.loads(previo["precios"]).items()}
    try:
        with conn:  # descuento y registro: juntos o nada
            precios = descontar_stock(conn, items)
            conn.execute(
                _SQL_REGISTRAR,
                (clave, "descontar", huella, json.dumps(items), json.dumps(precios)),
            )
    except sqlite3.IntegrityError:
        # Otra petición con la misma clave ganó la carrera; el rollback deshizo la nuestra.
        return descontar_idempotente(conn, clave, items)
    return precios


def reponer_idempotente(
    conn: sqlite3.Connection, clave: str, items: list[tuple[int, int]]
) -> None:
    """Repone una sola vez por clave (p. ej. 'pedido:7:anular')."""
    huella = _huella("reponer", items)
    previo = _movimiento(conn, clave)
    if previo is not None:
        if previo["huella"] != huella:
            raise ClaveReutilizada(clave)
        return
    try:
        with conn:
            reponer_stock(conn, items)
            conn.execute(_SQL_REGISTRAR, (clave, "reponer", huella, json.dumps(items), None))
    except sqlite3.IntegrityError:
        return  # otra petición ya repuso con esta clave; el rollback deshizo la nuestra


def revertir_descuento(conn: sqlite3.Connection, clave: str) -> None:
    """Compensa el descuento `clave`: repone exactamente lo que descontó, una sola vez.

    Si el descuento aún no llegó, deja una marca para que, si llega tarde, se rechace.
    """
    with conn:
        # Insertar la marca primero toma el bloqueo de escritura antes de leer: no hay
        # carrera con un descuento que llegue al mismo tiempo.
        try:
            conn.execute(_SQL_REGISTRAR, (clave, "revertir_previo", "", "[]", None))
            return  # no había descuento: queda la marca
        except sqlite3.IntegrityError:
            pass  # ya existe un movimiento con esta clave
        previo = _movimiento(conn, clave)
        if previo["tipo"] != "descontar":
            return
        # Marcar primero y reponer solo si esta petición fue la que marcó (sin doble reposición).
        cursor = conn.execute(
            "UPDATE movimientos_stock SET revertido = 1 WHERE clave = ? AND revertido = 0",
            (clave,),
        )
        if cursor.rowcount == 1:
            reponer_stock(conn, [tuple(par) for par in json.loads(previo["items"])])


# ============================================================
# API interna de stock: la usa el servicio Pedidos por HTTP (app/catalogo_cliente.py)
# ============================================================

router_stock = APIRouter(prefix="/stock", tags=["stock (interno)"])

ClaveIdempotencia = Annotated[
    str, Header(alias="Idempotency-Key", min_length=1, max_length=200)
]


@router_stock.post("/descontar", response_model=PreciosDescontados)
def post_descontar(
    mov: MovimientoStock, conn: Conexion, clave: ClaveIdempotencia
) -> PreciosDescontados:
    """Descuenta todo o nada y devuelve el precio de cada producto. Idempotente por clave."""
    items = [(i.producto_id, i.cantidad) for i in mov.items]
    try:
        precios = descontar_idempotente(conn, clave, items)
    except ProductoNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except (StockInsuficiente, ProductoInactivo, OperacionRevertida) as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    except ClaveReutilizada as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e
    return PreciosDescontados(precios=precios)


@router_stock.post("/reponer", status_code=status.HTTP_204_NO_CONTENT)
def post_reponer(mov: MovimientoStock, conn: Conexion, clave: ClaveIdempotencia) -> None:
    """Devuelve unidades al stock (anulaciones). Idempotente por clave."""
    try:
        reponer_idempotente(conn, clave, [(i.producto_id, i.cantidad) for i in mov.items])
    except ClaveReutilizada as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e


@router_stock.post("/revertir/{clave}", status_code=status.HTTP_204_NO_CONTENT)
def post_revertir(clave: str, conn: Conexion) -> None:
    """Compensa el descuento hecho con `clave`. Repetirlo no repone otra vez."""
    revertir_descuento(conn, clave)
