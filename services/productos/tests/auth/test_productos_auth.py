"""Autenticación y autorización sobre las rutas reales de productos."""

import pytest

from tests.conftest import bearer, claims_de, firmar_token

TECLADO = {"nombre": "Teclado", "descripcion": "", "precio": 45.5, "stock": 12}


@pytest.fixture
def producto_id(crear_producto):
    return crear_producto()


@pytest.fixture
def operaciones(producto_id):
    return {
        "crear": ("post", "/productos", TECLADO),
        "reemplazar": ("put", f"/productos/{producto_id}", TECLADO),
        "borrar": ("delete", f"/productos/{producto_id}", None),
        "reservar": ("post", f"/productos/{producto_id}/reservar", {"cantidad": 1}),
    }


def _llamar(cliente, operacion, headers=None):
    metodo, ruta, cuerpo = operacion
    return cliente.request(metodo, ruta, json=cuerpo, headers=headers)


@pytest.mark.parametrize("nombre", ["crear", "reemplazar", "borrar", "reservar"])
def test_sin_token_responde_401(cliente, operaciones, nombre):
    assert _llamar(cliente, operaciones[nombre]).status_code == 401


@pytest.mark.parametrize("nombre", ["crear", "reemplazar", "borrar"])
def test_un_cliente_no_puede_administrar_productos(cliente, operaciones, nombre, producto_id):
    assert _llamar(cliente, operaciones[nombre], bearer("cliente")).status_code == 403
    assert cliente.get(f"/productos/{producto_id}").json()["nombre"] == "Teclado"


def test_un_admin_no_puede_reservar(cliente, operaciones, producto_id):
    assert _llamar(cliente, operaciones["reservar"], bearer("admin")).status_code == 403
    assert cliente.get(f"/productos/{producto_id}").json()["stock"] == 12


def test_un_token_expirado_no_puede_crear(cliente):
    token = firmar_token(claims_de("admin", exp=1))
    assert cliente.post("/productos", json=TECLADO, headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_la_consulta_es_publica(cliente, producto_id):
    assert cliente.get("/productos").status_code == 200
    assert cliente.get(f"/productos/{producto_id}").status_code == 200
