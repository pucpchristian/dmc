"""Contexto Pedidos: clientes, pedidos, ítems y reporte de más vendidos.

Capas (ver docs/arquitectura.md, nivel 3):
- Repositorio: SQL parametrizado solo sobre tablas de Pedidos
  (clientes, pedidos, items_pedido).
- Servicio:    reglas de negocio: stock, total, transiciones de estado.
- Router:      endpoints HTTP.

Regla entre contextos: todo lo relativo a productos (precio, nombre, stock)
se pide al servicio de Catálogo; este módulo nunca toca la tabla productos.
"""

import sqlite3
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app import catalogo
from app.db import Conexion
from app.modelos import (
    CambioEstado,
    Cliente,
    ClienteCrear,
    EstadoPedido,
    Item,
    Pedido,
    PedidoCrear,
    ProductoVendido,
)

# Transiciones válidas (ver Glosario en AGENTS.md).
TRANSICIONES: dict[EstadoPedido, set[EstadoPedido]] = {
    EstadoPedido.PENDIENTE: {EstadoPedido.PAGADO, EstadoPedido.ANULADO},
    EstadoPedido.PAGADO: {EstadoPedido.ENTREGADO, EstadoPedido.ANULADO},
    EstadoPedido.ENTREGADO: set(),
    EstadoPedido.ANULADO: set(),
}

# ============================================================
# Errores del contexto
# ============================================================


class ClienteNoEncontrado(Exception):
    def __init__(self, cliente_id: int) -> None:
        super().__init__(f"El cliente {cliente_id} no existe")


class EmailDuplicado(Exception):
    def __init__(self, email: str) -> None:
        super().__init__(f"El email {email} ya está registrado")


class PedidoNoEncontrado(Exception):
    def __init__(self, pedido_id: int) -> None:
        super().__init__(f"El pedido {pedido_id} no existe")


class TransicionInvalida(Exception):
    def __init__(self, actual: EstadoPedido, nuevo: EstadoPedido) -> None:
        super().__init__(f"No se puede pasar de '{actual}' a '{nuevo}'")


# ============================================================
# Repositorio: clientes
# ============================================================


def crear_cliente(conn: sqlite3.Connection, datos: ClienteCrear) -> Cliente:
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO clientes (nombre, email) VALUES (?, ?)",
                (datos.nombre, datos.email),
            )
    except sqlite3.IntegrityError as e:
        if "clientes.email" in str(e):
            raise EmailDuplicado(str(datos.email)) from e
        raise
    return obtener_cliente(conn, cursor.lastrowid)


def obtener_cliente(conn: sqlite3.Connection, cliente_id: int) -> Cliente:
    fila = conn.execute(
        "SELECT id, nombre, email, creado_en FROM clientes WHERE id = ?", (cliente_id,)
    ).fetchone()
    if fila is None:
        raise ClienteNoEncontrado(cliente_id)
    return Cliente(**dict(fila))


SQL_CLIENTES = "SELECT id, nombre, email, creado_en FROM clientes ORDER BY nombre"
SQL_CLIENTE_POR_EMAIL = (
    "SELECT id, nombre, email, creado_en FROM clientes WHERE email = ? ORDER BY nombre"
)


def buscar_clientes(conn: sqlite3.Connection, email: str | None = None) -> list[Cliente]:
    """Todos los clientes, o el que tiene ese email (sin distinguir mayúsculas)."""
    if email is None:
        filas = conn.execute(SQL_CLIENTES)
    else:
        filas = conn.execute(SQL_CLIENTE_POR_EMAIL, (email,))
    return [Cliente(**dict(f)) for f in filas]


# ============================================================
# Repositorio: pedidos
# ============================================================


def _items_de(conn: sqlite3.Connection, pedido_id: int) -> list[Item]:
    filas = conn.execute(
        "SELECT producto_id, cantidad, precio_unitario FROM items_pedido"
        " WHERE pedido_id = ? ORDER BY id",
        (pedido_id,),
    ).fetchall()
    return [
        Item(
            producto_id=f["producto_id"],
            nombre=catalogo.obtener_producto(conn, f["producto_id"]).nombre,
            cantidad=f["cantidad"],
            precio_unitario=f["precio_unitario"],
            subtotal=f["cantidad"] * f["precio_unitario"],
        )
        for f in filas
    ]


def obtener_pedido(conn: sqlite3.Connection, pedido_id: int) -> Pedido:
    fila = conn.execute(
        "SELECT id, cliente_id, estado, total, creado_en FROM pedidos WHERE id = ?",
        (pedido_id,),
    ).fetchone()
    if fila is None:
        raise PedidoNoEncontrado(pedido_id)
    return Pedido(**dict(fila), items=_items_de(conn, pedido_id))


# Una consulta fija por combinación de filtros (¿hay estado?, ¿hay cliente?):
# "(? IS NULL OR col = ?)" obligaría a recorrer toda la tabla (SCAN).
SQL_IDS_PEDIDOS: dict[tuple[bool, bool], str] = {
    (False, False): "SELECT id FROM pedidos ORDER BY id DESC",
    (True, False): "SELECT id FROM pedidos WHERE estado = ? ORDER BY id DESC",
    (False, True): "SELECT id FROM pedidos WHERE cliente_id = ? ORDER BY id DESC",
    (True, True): (
        "SELECT id FROM pedidos WHERE estado = ? AND cliente_id = ? ORDER BY id DESC"
    ),
}


def listar_pedidos(
    conn: sqlite3.Connection,
    estado: EstadoPedido | None = None,
    cliente_id: int | None = None,
) -> list[Pedido]:
    """Pedidos, del más reciente al más antiguo; filtros opcionales por estado y cliente."""
    sql = SQL_IDS_PEDIDOS[(estado is not None, cliente_id is not None)]
    parametros = tuple(v for v in (estado, cliente_id) if v is not None)
    ids = conn.execute(sql, parametros).fetchall()
    return [obtener_pedido(conn, fila["id"]) for fila in ids]


# ============================================================
# Servicio
# ============================================================


def crear_pedido(conn: sqlite3.Connection, datos: PedidoCrear) -> Pedido:
    """Crea el pedido, descuenta stock y calcula el total en UNA transacción.

    Si falta stock de cualquier producto, no se guarda nada.
    """
    obtener_cliente(conn, datos.cliente_id)
    items = [(i.producto_id, i.cantidad) for i in datos.items]

    with conn:  # commit si todo sale bien; rollback si algo falla
        precios = catalogo.descontar_stock(conn, items)
        total = sum(precios[pid] * cantidad for pid, cantidad in items)
        cursor = conn.execute(
            "INSERT INTO pedidos (cliente_id, total) VALUES (?, ?)",
            (datos.cliente_id, total),
        )
        pedido_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO items_pedido (pedido_id, producto_id, cantidad, precio_unitario)"
            " VALUES (?, ?, ?, ?)",
            [(pedido_id, pid, cantidad, precios[pid]) for pid, cantidad in items],
        )
    return obtener_pedido(conn, pedido_id)


def cambiar_estado(
    conn: sqlite3.Connection, pedido_id: int, nuevo: EstadoPedido
) -> Pedido:
    """Aplica una transición válida. Anular devuelve el stock."""
    pedido = obtener_pedido(conn, pedido_id)
    if nuevo not in TRANSICIONES[pedido.estado]:
        raise TransicionInvalida(pedido.estado, nuevo)

    with conn:
        conn.execute("UPDATE pedidos SET estado = ? WHERE id = ?", (nuevo, pedido_id))
        if nuevo == EstadoPedido.ANULADO:
            catalogo.reponer_stock(conn, [(i.producto_id, i.cantidad) for i in pedido.items])
    return obtener_pedido(conn, pedido_id)


def mas_vendidos(conn: sqlite3.Connection, limite: int = 5) -> list[ProductoVendido]:
    """Ranking por unidades vendidas; excluye pedidos anulados."""
    filas = conn.execute(
        "SELECT i.producto_id, SUM(i.cantidad) AS cantidad_vendida"
        " FROM items_pedido i JOIN pedidos p ON p.id = i.pedido_id"
        " WHERE p.estado <> ?"
        " GROUP BY i.producto_id"
        " ORDER BY cantidad_vendida DESC, i.producto_id"
        " LIMIT ?",
        (EstadoPedido.ANULADO, limite),
    )
    return [
        ProductoVendido(
            producto_id=f["producto_id"],
            nombre=catalogo.obtener_producto(conn, f["producto_id"]).nombre,
            cantidad_vendida=f["cantidad_vendida"],
        )
        for f in filas
    ]


# ============================================================
# Router
# ============================================================

router = APIRouter(tags=["pedidos"])


@router.post("/clientes", response_model=Cliente, status_code=status.HTTP_201_CREATED)
def post_cliente(datos: ClienteCrear, conn: Conexion) -> Cliente:
    try:
        return crear_cliente(conn, datos)
    except EmailDuplicado as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e


@router.get("/clientes", response_model=list[Cliente])
def get_clientes(conn: Conexion, email: str | None = None) -> list[Cliente]:
    """Con ?email= sirve para avisar en pantalla si el email ya existe."""
    return buscar_clientes(conn, email.strip() if email else None)


@router.post("/pedidos", response_model=Pedido, status_code=status.HTTP_201_CREATED)
def post_pedido(datos: PedidoCrear, conn: Conexion) -> Pedido:
    try:
        return crear_pedido(conn, datos)
    except (ClienteNoEncontrado, catalogo.ProductoNoEncontrado) as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except (catalogo.StockInsuficiente, catalogo.ProductoInactivo) as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e


@router.get("/pedidos", response_model=list[Pedido])
def get_pedidos(conn: Conexion, estado: EstadoPedido | None = None) -> list[Pedido]:
    return listar_pedidos(conn, estado)


@router.get("/pedidos/{pedido_id}", response_model=Pedido)
def get_pedido(pedido_id: int, conn: Conexion) -> Pedido:
    try:
        return obtener_pedido(conn, pedido_id)
    except PedidoNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e


@router.patch("/pedidos/{pedido_id}/estado", response_model=Pedido)
def patch_estado(pedido_id: int, cambio: CambioEstado, conn: Conexion) -> Pedido:
    try:
        return cambiar_estado(conn, pedido_id, cambio.estado)
    except PedidoNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except TransicionInvalida as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e


@router.get("/reportes/mas-vendidos", response_model=list[ProductoVendido])
def get_mas_vendidos(
    conn: Conexion, limite: Annotated[int, Query(gt=0, le=50)] = 5
) -> list[ProductoVendido]:
    return mas_vendidos(conn, limite)
