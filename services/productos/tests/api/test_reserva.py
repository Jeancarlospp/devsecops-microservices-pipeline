import pytest

from tests.conftest import bearer

CLIENTE = bearer("cliente")


def _reservar(cliente, producto_id, cuerpo):
    return cliente.post(f"/productos/{producto_id}/reservar", json=cuerpo, headers=CLIENTE)


def test_reserva_y_responde_el_stock_restante(cliente, crear_producto):
    producto_id = crear_producto(stock=12)
    respuesta = _reservar(cliente, producto_id, {"cantidad": 2})
    assert respuesta.status_code == 200
    assert respuesta.json() == {"producto_id": producto_id, "cantidad_reservada": 2, "stock_restante": 10}
    assert cliente.get(f"/productos/{producto_id}").json()["stock"] == 10


def test_puede_reservar_todo_el_stock(cliente, crear_producto):
    producto_id = crear_producto(stock=3)
    assert _reservar(cliente, producto_id, {"cantidad": 3}).json()["stock_restante"] == 0


def test_stock_insuficiente_responde_409_sin_cambiar_el_stock(cliente, crear_producto):
    producto_id = crear_producto(stock=1)
    assert _reservar(cliente, producto_id, {"cantidad": 2}).status_code == 409
    assert cliente.get(f"/productos/{producto_id}").json()["stock"] == 1


def test_producto_inexistente_responde_404(cliente):
    assert _reservar(cliente, 999, {"cantidad": 1}).status_code == 404


@pytest.mark.parametrize(
    "cuerpo",
    [{}, {"cantidad": 0}, {"cantidad": 101}, {"cantidad": 2.5}, {"cantidad": "2"}, {"cantidad": 1, "extra": 1}],
    ids=["sin cantidad", "cero", "101", "decimal", "texto", "campo extra"],
)
def test_cantidad_invalida_responde_400(cliente, crear_producto, cuerpo):
    assert _reservar(cliente, crear_producto(), cuerpo).status_code == 400


def test_id_invalido_responde_400(cliente):
    assert _reservar(cliente, "abc", {"cantidad": 1}).status_code == 400
