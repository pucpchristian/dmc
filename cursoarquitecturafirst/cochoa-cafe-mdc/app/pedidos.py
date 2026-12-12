"""Contexto Pedidos: clientes, pedidos, ítems y reporte de más vendidos.

Capas (ver docs/arquitectura.md, nivel 3):
- Repositorio: SQL parametrizado solo sobre tablas de Pedidos
  (clientes, pedidos, items_pedido).
- Servicio:    reglas de negocio: stock, total, transiciones de estado.
- Router:      endpoints HTTP.

Regla entre contextos (ADR-0003): precio, nombre y stock se piden al servicio
Catálogo POR HTTP (app/catalogo_cliente.py); este módulo no importa app.catalogo
ni toca la tabla productos.

Sin transacción común entre servicios: cada paso en el Catálogo se confirma por
separado y, si el paso local falla, se COMPENSA con la operación inversa. Nunca se
llama al Catálogo con una transacción local abierta: ambos escriben en el mismo
archivo SQLite y se bloquearían mutuamente.
"""

import sqlite3
import uuid
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query, status

from app.catalogo_cliente import (
    Catalogo,
    CatalogoCliente,
    CatalogoNoDisponible,
    ClaveReutilizada,
    ProductoNoEncontrado,
    StockRechazado,
)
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


def _items_de(
    conn: sqlite3.Connection, pedido_id: int, cat: CatalogoCliente
) -> list[Item]:
    filas = conn.execute(
        "SELECT producto_id, cantidad, precio_unitario FROM items_pedido"
        " WHERE pedido_id = ? ORDER BY id",
        (pedido_id,),
    ).fetchall()
    return [
        Item(
            producto_id=f["producto_id"],
            nombre=cat.producto(f["producto_id"]).nombre,  # HTTP (con caché por petición)
            cantidad=f["cantidad"],
            precio_unitario=f["precio_unitario"],
            subtotal=f["cantidad"] * f["precio_unitario"],
        )
        for f in filas
    ]


def obtener_pedido(conn: sqlite3.Connection, pedido_id: int, cat: CatalogoCliente) -> Pedido:
    fila = conn.execute(
        "SELECT id, cliente_id, estado, total, creado_en FROM pedidos WHERE id = ?",
        (pedido_id,),
    ).fetchone()
    if fila is None:
        raise PedidoNoEncontrado(pedido_id)
    return Pedido(**dict(fila), items=_items_de(conn, pedido_id, cat))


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
    cat: CatalogoCliente,
    estado: EstadoPedido | None = None,
    cliente_id: int | None = None,
) -> list[Pedido]:
    """Pedidos, del más reciente al más antiguo; filtros opcionales por estado y cliente."""
    sql = SQL_IDS_PEDIDOS[(estado is not None, cliente_id is not None)]
    parametros = tuple(v for v in (estado, cliente_id) if v is not None)
    ids = conn.execute(sql, parametros).fetchall()
    return [obtener_pedido(conn, fila["id"], cat) for fila in ids]


def _guardar_pedido(
    conn: sqlite3.Connection,
    cliente_id: int,
    items: list[tuple[int, int]],
    precios: dict[int, int],
    clave: str,
) -> int:
    """Inserta pedido e ítems en una transacción local y devuelve el id."""
    total = sum(precios[pid] * cantidad for pid, cantidad in items)
    with conn:
        cursor = conn.execute(
            "INSERT INTO pedidos (cliente_id, total, clave_idempotencia) VALUES (?, ?, ?)",
            (cliente_id, total, clave),
        )
        pedido_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO items_pedido (pedido_id, producto_id, cantidad, precio_unitario)"
            " VALUES (?, ?, ?, ?)",
            [(pedido_id, pid, cantidad, precios[pid]) for pid, cantidad in items],
        )
    return pedido_id


# ============================================================
# Servicio
# ============================================================


def _pedido_por_clave(conn: sqlite3.Connection, clave: str) -> int | None:
    fila = conn.execute(
        "SELECT id FROM pedidos WHERE clave_idempotencia = ?", (clave,)
    ).fetchone()
    return fila["id"] if fila else None


def _repeticion(
    conn: sqlite3.Connection, pedido_id: int, datos: PedidoCrear, cat: CatalogoCliente
) -> Pedido:
    """Devuelve el pedido ya creado con esta clave, si la petición es la misma."""
    pedido = obtener_pedido(conn, pedido_id, cat)
    mismos_items = sorted((i.producto_id, i.cantidad) for i in pedido.items) == sorted(
        (i.producto_id, i.cantidad) for i in datos.items
    )
    if pedido.cliente_id != datos.cliente_id or not mismos_items:
        raise ClaveReutilizada(f"La clave ya se usó con otro contenido (pedido {pedido_id})")
    return pedido


def _revertir_sin_fallar(cat: CatalogoCliente, clave_stock: str) -> None:
    """Compensación de mejor esfuerzo: si el Catálogo tampoco responde, no se puede más."""
    try:
        cat.revertir_descuento(clave_stock)
    except CatalogoNoDisponible:
        pass


def crear_pedido(
    conn: sqlite3.Connection,
    datos: PedidoCrear,
    cat: CatalogoCliente,
    clave: str | None = None,
) -> Pedido:
    """Paso 1: el Catálogo descuenta stock (todo o nada) y devuelve precios.
    Paso 2: se guarda el pedido localmente. Si el paso 2 falla, se COMPENSA
    revirtiendo ese descuento concreto en el Catálogo.

    Idempotencia: `clave` (cabecera Idempotency-Key) identifica el pedido. Repetir la
    petición devuelve el mismo pedido; el Catálogo descuenta una sola vez por clave,
    aunque Pedidos reintente porque se perdió una respuesta.
    """
    obtener_cliente(conn, datos.cliente_id)
    items = [(i.producto_id, i.cantidad) for i in datos.items]
    clave = clave or uuid.uuid4().hex  # sin clave del cliente: única por petición
    if (existente := _pedido_por_clave(conn, clave)) is not None:
        return _repeticion(conn, existente, datos, cat)

    clave_stock = f"pedido:{clave}"
    try:
        precios = cat.descontar_stock(clave_stock, items)
    except CatalogoNoDisponible:
        _revertir_sin_fallar(cat, clave_stock)  # por si se aplicó y se perdió la respuesta
        raise

    try:
        pedido_id = _guardar_pedido(conn, datos.cliente_id, items, precios, clave)
    except sqlite3.IntegrityError as e:
        if "clave_idempotencia" in str(e):  # otra petición con la misma clave ganó
            return _repeticion(conn, _pedido_por_clave(conn, clave), datos, cat)
        _revertir_sin_fallar(cat, clave_stock)
        raise
    except Exception:
        _revertir_sin_fallar(cat, clave_stock)  # compensación
        raise
    return obtener_pedido(conn, pedido_id, cat)


def cambiar_estado(
    conn: sqlite3.Connection, pedido_id: int, nuevo: EstadoPedido, cat: CatalogoCliente
) -> Pedido:
    """Aplica una transición válida. Anular devuelve el stock en el Catálogo.

    El UPDATE solo se aplica si el estado sigue siendo el leído: si otra petición
    lo cambió entre medio, se rechaza (evita, p. ej., reponer stock dos veces).
    """
    pedido = obtener_pedido(conn, pedido_id, cat)
    if nuevo not in TRANSICIONES[pedido.estado]:
        raise TransicionInvalida(pedido.estado, nuevo)

    with conn:
        cursor = conn.execute(
            "UPDATE pedidos SET estado = ? WHERE id = ? AND estado = ?",
            (nuevo, pedido_id, pedido.estado),
        )
    if cursor.rowcount == 0:
        raise TransicionInvalida(pedido.estado, nuevo)

    if nuevo == EstadoPedido.ANULADO:
        try:
            # Clave fija por pedido: aunque se anule otra vez tras un fallo, repone una vez.
            cat.reponer_stock(
                f"pedido:{pedido_id}:anular",
                [(i.producto_id, i.cantidad) for i in pedido.items],
            )
        except CatalogoNoDisponible:
            with conn:  # compensación: el pedido vuelve a su estado anterior
                conn.execute(
                    "UPDATE pedidos SET estado = ? WHERE id = ? AND estado = ?",
                    (pedido.estado, pedido_id, nuevo),
                )
            raise
    return obtener_pedido(conn, pedido_id, cat)


def mas_vendidos(
    conn: sqlite3.Connection, cat: CatalogoCliente, limite: int = 5
) -> list[ProductoVendido]:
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
            nombre=cat.producto(f["producto_id"]).nombre,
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
def post_pedido(
    datos: PedidoCrear,
    conn: Conexion,
    cat: Catalogo,
    clave: Annotated[
        str | None, Header(alias="Idempotency-Key", min_length=1, max_length=200)
    ] = None,
) -> Pedido:
    """Con la cabecera Idempotency-Key, repetir la petición devuelve el mismo pedido."""
    try:
        return crear_pedido(conn, datos, cat, clave)
    except (ClienteNoEncontrado, ProductoNoEncontrado) as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except StockRechazado as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    except ClaveReutilizada as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e


@router.get("/pedidos", response_model=list[Pedido])
def get_pedidos(
    conn: Conexion, cat: Catalogo, estado: EstadoPedido | None = None
) -> list[Pedido]:
    return listar_pedidos(conn, cat, estado)


@router.get("/pedidos/{pedido_id}", response_model=Pedido)
def get_pedido(pedido_id: int, conn: Conexion, cat: Catalogo) -> Pedido:
    try:
        return obtener_pedido(conn, pedido_id, cat)
    except PedidoNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e


@router.patch("/pedidos/{pedido_id}/estado", response_model=Pedido)
def patch_estado(
    pedido_id: int, cambio: CambioEstado, conn: Conexion, cat: Catalogo
) -> Pedido:
    try:
        return cambiar_estado(conn, pedido_id, cambio.estado, cat)
    except PedidoNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except TransicionInvalida as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e


@router.get("/reportes/mas-vendidos", response_model=list[ProductoVendido])
def get_mas_vendidos(
    conn: Conexion, cat: Catalogo, limite: Annotated[int, Query(gt=0, le=50)] = 5
) -> list[ProductoVendido]:
    return mas_vendidos(conn, cat, limite)
