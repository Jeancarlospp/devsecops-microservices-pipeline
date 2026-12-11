"""Flujo funcional completo desde el registro hasta la consulta del pedido."""

from conftest import AUTH_URL, PEDIDOS_URL, PRODUCTOS_URL


def test_registro_login_y_perfil(cliente_http, cliente_uno):
    respuesta = cliente_http.get(f"{AUTH_URL}/auth/perfil", headers={"Authorization": f"Bearer {cliente_uno}"})
    assert respuesta.status_code == 200
    assert respuesta.json()["email"] == "ana@e2e.tienda.local"
    assert respuesta.json()["rol"] == "cliente"


def test_compra_consulta_pedido_y_descuenta_stock(cliente_http, administrador, cliente_uno):
    headers_admin = {"Authorization": f"Bearer {administrador}"}
    headers_cliente = {"Authorization": f"Bearer {cliente_uno}"}
    producto = cliente_http.post(
        f"{PRODUCTOS_URL}/productos",
        headers=headers_admin,
        json={"nombre": "Teclado E2E", "descripcion": "Producto de prueba", "precio": 45.5, "stock": 4},
    )
    assert producto.status_code == 201, producto.text
    producto_id = producto.json()["id"]

    compra = cliente_http.post(
        f"{PEDIDOS_URL}/pedidos",
        headers=headers_cliente,
        json={"producto_id": producto_id, "cantidad": 2},
    )
    assert compra.status_code == 201, compra.text
    pedido = compra.json()
    assert pedido["usuario_id"] == int(
        cliente_http.get(f"{AUTH_URL}/auth/perfil", headers=headers_cliente).json()["id"]
    )
    assert pedido["producto_id"] == producto_id
    assert pedido["cantidad"] == 2
    assert pedido["precio_unitario"] == 45.5
    assert pedido["total"] == 91
    assert pedido["estado"] == "confirmado"

    consulta = cliente_http.get(f"{PEDIDOS_URL}/pedidos/{pedido['id']}", headers=headers_cliente)
    assert consulta.status_code == 200
    assert consulta.json() == pedido

    listado = cliente_http.get(f"{PEDIDOS_URL}/pedidos", headers=headers_cliente)
    assert listado.status_code == 200
    assert pedido in listado.json()

    listado_admin = cliente_http.get(f"{PEDIDOS_URL}/pedidos", headers=headers_admin)
    assert listado_admin.status_code == 200
    assert pedido in listado_admin.json()

    inventario = cliente_http.get(f"{PRODUCTOS_URL}/productos/{producto_id}")
    assert inventario.status_code == 200
    assert inventario.json()["stock"] == 2


def test_rechaza_pedido_invalido_sin_reservar_stock(cliente_http, administrador, cliente_uno):
    headers_admin = {"Authorization": f"Bearer {administrador}"}
    headers_cliente = {"Authorization": f"Bearer {cliente_uno}"}
    producto = cliente_http.post(
        f"{PRODUCTOS_URL}/productos",
        headers=headers_admin,
        json={"nombre": "Audífonos E2E", "descripcion": "Producto de prueba", "precio": 19.99, "stock": 3},
    )
    assert producto.status_code == 201, producto.text
    producto_id = producto.json()["id"]

    pedido = cliente_http.post(
        f"{PEDIDOS_URL}/pedidos",
        headers=headers_cliente,
        json={"producto_id": producto_id, "cantidad": 0},
    )
    assert pedido.status_code == 400
    inventario = cliente_http.get(f"{PRODUCTOS_URL}/productos/{producto_id}")
    assert inventario.json()["stock"] == 3


def test_stock_insuficiente_responde_409_sin_crear_pedido(cliente_http, administrador, cliente_uno):
    headers_admin = {"Authorization": f"Bearer {administrador}"}
    headers_cliente = {"Authorization": f"Bearer {cliente_uno}"}
    producto = cliente_http.post(
        f"{PRODUCTOS_URL}/productos",
        headers=headers_admin,
        json={"nombre": "Monitor E2E", "descripcion": "Producto de prueba", "precio": 150, "stock": 1},
    )
    assert producto.status_code == 201, producto.text
    producto_id = producto.json()["id"]
    pedidos_antes = cliente_http.get(f"{PEDIDOS_URL}/pedidos", headers=headers_cliente)
    assert pedidos_antes.status_code == 200, pedidos_antes.text

    pedido = cliente_http.post(
        f"{PEDIDOS_URL}/pedidos",
        headers=headers_cliente,
        json={"producto_id": producto_id, "cantidad": 2},
    )
    assert pedido.status_code == 409
    assert cliente_http.get(f"{PRODUCTOS_URL}/productos/{producto_id}").json()["stock"] == 1
    pedidos_despues = cliente_http.get(f"{PEDIDOS_URL}/pedidos", headers=headers_cliente)
    assert pedidos_despues.status_code == 200, pedidos_despues.text
    assert pedidos_despues.json() == pedidos_antes.json()
