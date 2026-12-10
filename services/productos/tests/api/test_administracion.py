import pytest

from tests.conftest import bearer

TECLADO = {"nombre": "Teclado", "descripcion": "Mecánico, USB", "precio": 45.5, "stock": 12}
ADMIN = bearer("admin")


def test_crea_un_producto_y_responde_201(cliente):
    respuesta = cliente.post("/productos", json=TECLADO, headers=ADMIN)
    assert respuesta.status_code == 201
    creado = respuesta.json()
    assert creado == {"id": creado["id"], **TECLADO}
    assert cliente.get(f"/productos/{creado['id']}").json() == creado


@pytest.mark.parametrize("precio", [19.99, 0.01, 1000, 99999999.99])
def test_conserva_el_precio_exacto(cliente, precio):
    respuesta = cliente.post("/productos", json={**TECLADO, "precio": precio}, headers=ADMIN)
    assert respuesta.json()["precio"] == precio


def test_reemplaza_un_producto(cliente, crear_producto):
    producto_id = crear_producto()
    nuevo = {"nombre": "Teclado 2", "descripcion": "", "precio": 50, "stock": 0}
    respuesta = cliente.put(f"/productos/{producto_id}", json=nuevo, headers=ADMIN)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": producto_id, **nuevo}


def test_reemplazar_un_producto_inexistente_responde_404(cliente):
    assert cliente.put("/productos/999", json=TECLADO, headers=ADMIN).status_code == 404


def test_borra_un_producto(cliente, crear_producto):
    producto_id = crear_producto()
    respuesta = cliente.delete(f"/productos/{producto_id}", headers=ADMIN)
    assert respuesta.status_code == 204
    assert respuesta.content == b""
    assert cliente.get(f"/productos/{producto_id}").status_code == 404
    assert cliente.delete(f"/productos/{producto_id}", headers=ADMIN).status_code == 404


@pytest.mark.parametrize(
    "cuerpo",
    [
        pytest.param({k: v for k, v in TECLADO.items() if k != "stock"}, id="falta stock"),
        pytest.param({**TECLADO, "id": 5}, id="campo id no permitido"),
        pytest.param({**TECLADO, "nombre": ""}, id="nombre vacío"),
        pytest.param({**TECLADO, "nombre": "   "}, id="nombre solo espacios"),
        pytest.param({**TECLADO, "nombre": "a" * 101}, id="nombre de 101"),
        pytest.param({**TECLADO, "nombre": 5}, id="nombre no es texto"),
        pytest.param({**TECLADO, "descripcion": "a" * 501}, id="descripción de 501"),
        pytest.param({**TECLADO, "precio": 0}, id="precio cero"),
        pytest.param({**TECLADO, "precio": -1}, id="precio negativo"),
        pytest.param({**TECLADO, "precio": 45.555}, id="precio con 3 decimales"),
        pytest.param({**TECLADO, "precio": "45.5"}, id="precio como texto"),
        pytest.param({**TECLADO, "precio": True}, id="precio booleano"),
        pytest.param({**TECLADO, "precio": 1e10}, id="precio demasiado grande"),
        pytest.param({**TECLADO, "stock": -1}, id="stock negativo"),
        pytest.param({**TECLADO, "stock": 1.5}, id="stock decimal"),
        pytest.param({**TECLADO, "stock": "3"}, id="stock como texto"),
        pytest.param({**TECLADO, "stock": 2**63}, id="stock mayor que el entero de SQLite"),
        pytest.param([TECLADO], id="cuerpo que es una lista"),
    ],
)
def test_entrada_invalida_responde_400(cliente, cuerpo):
    assert cliente.post("/productos", json=cuerpo, headers=ADMIN).status_code == 400


@pytest.mark.parametrize("valor", ["NaN", "Infinity"])
def test_precio_no_finito_responde_400(cliente, valor):
    cuerpo = f'{{"nombre": "X", "descripcion": "", "precio": {valor}, "stock": 1}}'
    headers = {**ADMIN, "Content-Type": "application/json"}
    assert cliente.post("/productos", content=cuerpo, headers=headers).status_code == 400


def test_json_mal_formado_responde_400(cliente):
    headers = {**ADMIN, "Content-Type": "application/json"}
    assert cliente.post("/productos", content='{"nombre": ', headers=headers).status_code == 400
