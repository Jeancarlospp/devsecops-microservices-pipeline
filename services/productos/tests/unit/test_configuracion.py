import pytest

from app.configuracion import ErrorConfiguracion, cargar_configuracion
from tests.conftest import SECRETO_DE_PRUEBA


def test_valores_por_defecto_con_solo_jwt_secret():
    configuracion = cargar_configuracion({"JWT_SECRET": SECRETO_DE_PRUEBA})
    assert (configuracion.puerto, configuracion.ruta_base_datos) == (8000, ":memory:")


def test_lee_port_y_db_path():
    entorno = {"JWT_SECRET": SECRETO_DE_PRUEBA, "PORT": "9000", "DB_PATH": "/app/data/productos.db"}
    configuracion = cargar_configuracion(entorno)
    assert (configuracion.puerto, configuracion.ruta_base_datos) == (9000, "/app/data/productos.db")


@pytest.mark.parametrize("valor", [None, "corto", " " * 40])
def test_no_arranca_sin_jwt_secret_valido(valor):
    entorno = {} if valor is None else {"JWT_SECRET": valor}
    with pytest.raises(ErrorConfiguracion, match="JWT_SECRET .* al menos 32 caracteres"):
        cargar_configuracion(entorno)


@pytest.mark.parametrize("puerto", ["0", "70000", "abc", "30.5", "-1"])
def test_rechaza_port_invalido(puerto):
    with pytest.raises(ErrorConfiguracion, match="PORT"):
        cargar_configuracion({"JWT_SECRET": SECRETO_DE_PRUEBA, "PORT": puerto})


def test_el_mensaje_no_incluye_valores():
    with pytest.raises(ErrorConfiguracion) as error:
        cargar_configuracion({"JWT_SECRET": "valor-secreto-corto"})
    assert "valor-secreto-corto" not in str(error.value)
    assert str(error.value).startswith("El servicio productos no puede arrancar:")


def test_port_con_digitos_no_ascii_da_un_mensaje_claro():
    with pytest.raises(ErrorConfiguracion, match="PORT"):
        cargar_configuracion({"JWT_SECRET": SECRETO_DE_PRUEBA, "PORT": "²"})
