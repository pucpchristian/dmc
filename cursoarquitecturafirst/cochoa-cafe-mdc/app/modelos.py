"""Modelos Pydantic de CaféDMC: entrada y salida de la API.

Reflejan db/schema.sql. Solo validan forma y formato de los datos; las reglas de
negocio (stock suficiente, transiciones de estado) van en los servicios.
Dinero en céntimos (int): 1050 = S/ 10.50.
"""

from enum import StrEnum

from pydantic import BaseModel, EmailStr, Field, field_validator

# ============================================================
# Contexto Catálogo
# ============================================================


class Categoria(BaseModel):
    id: int
    nombre: str


class Producto(BaseModel):
    id: int
    categoria_id: int
    categoria: str
    nombre: str
    precio: int = Field(gt=0, description="Precio en céntimos")
    stock: int = Field(ge=0)
    activo: bool


# ============================================================
# Contexto Pedidos: clientes
# ============================================================


class ClienteCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    email: EmailStr | None = None

    @field_validator("nombre")
    @classmethod
    def nombre_sin_espacios(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("El nombre no puede estar vacío")
        return valor

    @field_validator("email", mode="before")
    @classmethod
    def email_vacio_es_none(cls, valor: object) -> object:
        """Un email vacío ("" o espacios) se guarda como NULL, no como ''."""
        if isinstance(valor, str) and not valor.strip():
            return None
        return valor.strip() if isinstance(valor, str) else valor


class Cliente(BaseModel):
    id: int
    nombre: str
    email: EmailStr | None
    creado_en: str


class ClienteDetalle(BaseModel):
    """Datos públicos de un cliente: solo id, nombre y email."""

    id: int
    nombre: str
    email: EmailStr | None


# ============================================================
# Contexto Pedidos: pedidos e ítems
# ============================================================


class EstadoPedido(StrEnum):
    """Estados válidos (ver Glosario en AGENTS.md)."""

    PENDIENTE = "pendiente"
    PAGADO = "pagado"
    ENTREGADO = "entregado"
    ANULADO = "anulado"


class ItemCrear(BaseModel):
    producto_id: int = Field(gt=0)
    cantidad: int = Field(gt=0, le=100)


class PedidoCrear(BaseModel):
    cliente_id: int = Field(gt=0)
    items: list[ItemCrear] = Field(min_length=1)

    @field_validator("items")
    @classmethod
    def sin_productos_repetidos(cls, items: list[ItemCrear]) -> list[ItemCrear]:
        ids = [item.producto_id for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("Un producto solo puede aparecer una vez; suma su cantidad")
        return items


class MovimientoStock(BaseModel):
    """Cuerpo de POST /stock/descontar y /stock/reponer (API interna del Catálogo)."""

    items: list[ItemCrear] = Field(min_length=1)


class PreciosDescontados(BaseModel):
    """Respuesta de POST /stock/descontar: precio en céntimos de cada producto."""

    precios: dict[int, int]


class Item(BaseModel):
    producto_id: int
    nombre: str
    cantidad: int
    precio_unitario: int = Field(description="Precio en céntimos al momento de la venta")
    subtotal: int


class Pedido(BaseModel):
    id: int
    cliente_id: int
    estado: EstadoPedido
    total: int = Field(description="Total en céntimos")
    creado_en: str
    items: list[Item]


class CambioEstado(BaseModel):
    estado: EstadoPedido


# ============================================================
# Reportes
# ============================================================


class ProductoVendido(BaseModel):
    producto_id: int
    nombre: str
    cantidad_vendida: int
