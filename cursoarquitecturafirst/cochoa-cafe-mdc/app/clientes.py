"""Endpoints de consulta de clientes.

La tabla clientes pertenece al contexto Pedidos (ver ADR 0002): este módulo
reutiliza su repositorio (pedidos.obtener_cliente) en vez de duplicar el SQL.
"""

from fastapi import APIRouter, HTTPException, status

from app import pedidos
from app.catalogo_cliente import Catalogo
from app.db import Conexion
from app.modelos import ClienteDetalle, Pedido

router = APIRouter(tags=["clientes"])


@router.get("/clientes/{cliente_id}", response_model=ClienteDetalle)
def get_cliente(cliente_id: int, conn: Conexion) -> ClienteDetalle:
    try:
        cliente = pedidos.obtener_cliente(conn, cliente_id)
    except pedidos.ClienteNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    return ClienteDetalle(id=cliente.id, nombre=cliente.nombre, email=cliente.email)


@router.get("/clientes/{cliente_id}/pedidos", response_model=list[Pedido])
def get_pedidos_de_cliente(cliente_id: int, conn: Conexion, cat: Catalogo) -> list[Pedido]:
    """Pedidos del cliente, del más reciente al más antiguo (lista vacía si no tiene)."""
    try:
        pedidos.obtener_cliente(conn, cliente_id)
    except pedidos.ClienteNoEncontrado as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    return pedidos.listar_pedidos(conn, cat, cliente_id=cliente_id)
