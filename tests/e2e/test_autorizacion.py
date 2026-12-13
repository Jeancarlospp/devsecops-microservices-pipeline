"""Autenticación y autorización reales entre los tres servicios."""

from conftest import AUTH_URL, PEDIDOS_URL, PRODUCTOS_URL


def test_usuario_no_puede_consultar_pedido_ajeno(cliente_http, administrador, cliente_uno, cliente_dos):
    headers_admin = {"Authorization": f"Bearer {administrador}"}
    headers_uno = {"Authorization": f"Bearer {cliente_uno}"}
    headers_dos = {"Authorization": f"Bearer {cliente_dos}"}
    producto = cliente_http.post(
        f"{PRODUCTOS_URL}/productos",
        headers=headers_admin,
        json={"nombre": "Mouse E2E", "descripcion": "Producto de prueba", "precio": 12.25, "stock": 3},
    )
    assert producto.status_code == 201, producto.text
    compra = cliente_http.post(
        f"{PEDIDOS_URL}/pedidos",
        headers=headers_uno,
        json={"producto_id": producto.json()["id"], "cantidad": 1},
    )
    assert compra.status_code == 201, compra.text

    ajeno = cliente_http.get(f"{PEDIDOS_URL}/pedidos/{compra.json()['id']}", headers=headers_dos)
    assert ajeno.status_code == 404
    listado = cliente_http.get(f"{PEDIDOS_URL}/pedidos", headers=headers_dos)
    assert listado.status_code == 200
    assert all(pedido["usuario_id"] != compra.json()["usuario_id"] for pedido in listado.json())


def test_admin_no_puede_crear_pedidos_y_cliente_no_puede_administrar_productos(
    cliente_http, administrador, cliente_uno
):
    headers_admin = {"Authorization": f"Bearer {administrador}"}
    headers_cliente = {"Authorization": f"Bearer {cliente_uno}"}
    pedido = cliente_http.post(f"{PEDIDOS_URL}/pedidos", headers=headers_admin, json={"producto_id": 1, "cantidad": 1})
    assert pedido.status_code == 403

    alta_producto = cliente_http.post(
        f"{PRODUCTOS_URL}/productos",
        headers=headers_cliente,
        json={"nombre": "No permitido", "descripcion": "", "precio": 1, "stock": 1},
    )
    assert alta_producto.status_code == 403


def test_endpoints_protegidos_rechazan_token_ausente(cliente_http):
    assert cliente_http.get(f"{AUTH_URL}/auth/perfil").status_code == 401
    assert cliente_http.get(f"{PEDIDOS_URL}/pedidos").status_code == 401
