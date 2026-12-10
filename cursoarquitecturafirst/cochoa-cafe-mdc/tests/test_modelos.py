import pytest
from pydantic import ValidationError

from app.modelos import ClienteCrear, EstadoPedido, PedidoCrear


def test_cliente_email_es_opcional() -> None:
    assert ClienteCrear(nombre="Ana").email is None


@pytest.mark.parametrize("vacio", ["", "   "])
def test_cliente_email_vacio_se_convierte_en_none(vacio: str) -> None:
    assert ClienteCrear(nombre="Ana", email=vacio).email is None


def test_cliente_email_invalido_se_rechaza() -> None:
    with pytest.raises(ValidationError):
        ClienteCrear(nombre="Ana", email="no-es-email")


def test_cliente_nombre_en_blanco_se_rechaza() -> None:
    with pytest.raises(ValidationError):
        ClienteCrear(nombre="   ")


def test_pedido_requiere_al_menos_un_item() -> None:
    with pytest.raises(ValidationError):
        PedidoCrear(cliente_id=1, items=[])


@pytest.mark.parametrize("cantidad", [0, -1])
def test_item_cantidad_debe_ser_positiva(cantidad: int) -> None:
    with pytest.raises(ValidationError):
        PedidoCrear(cliente_id=1, items=[{"producto_id": 1, "cantidad": cantidad}])


def test_pedido_rechaza_producto_repetido() -> None:
    with pytest.raises(ValidationError, match="una vez"):
        PedidoCrear(
            cliente_id=1,
            items=[{"producto_id": 1, "cantidad": 1}, {"producto_id": 1, "cantidad": 2}],
        )


def test_estados_coinciden_con_el_esquema() -> None:
    assert {e.value for e in EstadoPedido} == {
        "pendiente", "en_preparacion", "listo", "entregado", "cancelado",
    }
