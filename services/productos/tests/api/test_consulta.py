import pytest

from tests.conftest import TECLADO


def test_lista_vacia(cliente):
    respuesta = cliente.get("/productos")
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_lista_los_productos_sin_token(cliente, crear_producto):
    crear_producto()
    crear_producto(nombre="Ratón", descripcion="", precio=15, stock=0)
    assert [p["nombre"] for p in cliente.get("/productos").json()] == ["Teclado", "Ratón"]


def test_busca_por_parte_del_nombre(cliente, crear_producto):
    crear_producto()
    crear_producto(nombre="Ratón", descripcion="", precio=15, stock=0)
    respuesta = cliente.get("/productos", params={"nombre": "tecla"})
    assert respuesta.status_code == 200
    assert [p["nombre"] for p in respuesta.json()] == ["Teclado"]
    assert cliente.get("/productos", params={"nombre": "monitor"}).json() == []


def test_la_busqueda_no_interpreta_sql(cliente, crear_producto):
    crear_producto()
    assert cliente.get("/productos", params={"nombre": "' OR '1'='1"}).json() == []


@pytest.mark.parametrize("nombre", ["", "x" * 101])
def test_texto_de_busqueda_invalido_responde_400(cliente, nombre):
    respuesta = cliente.get("/productos", params={"nombre": nombre})
    assert respuesta.status_code == 400
    assert all(set(error) == {"campo", "error"} for error in respuesta.json()["detail"])


def test_busca_por_descripcion(cliente, crear_producto):
    crear_producto()
    crear_producto(nombre="Ratón", descripcion="Inalámbrico", precio=15, stock=0)
    respuesta = cliente.get("/productos/buscar", params={"descripcion": "USB"})
    assert respuesta.status_code == 200
    assert [p["nombre"] for p in respuesta.json()] == ["Teclado"]
    assert cliente.get("/productos/buscar", params={"descripcion": "' OR '1'='1"}).json() == []


def test_obtiene_un_producto_con_el_formato_del_contrato(cliente, crear_producto):
    producto_id = crear_producto()
    respuesta = cliente.get(f"/productos/{producto_id}")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": producto_id, **TECLADO}


def test_producto_inexistente_responde_404(cliente):
    assert cliente.get("/productos/999").status_code == 404


@pytest.mark.parametrize("producto_id", ["abc", "0", "-1", "1.5", "1e3", str(2**63)])
def test_id_invalido_responde_400(cliente, producto_id):
    respuesta = cliente.get(f"/productos/{producto_id}")
    assert respuesta.status_code == 400
    # Solo campo y mensaje: nunca el valor recibido ("input") como hace FastAPI por defecto.
    assert all(set(error) == {"campo", "error"} for error in respuesta.json()["detail"])
