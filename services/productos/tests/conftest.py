"""Fixtures compartidas: configuración de prueba y cliente HTTP."""

import pytest
from fastapi.testclient import TestClient

from app.configuracion import Configuracion
from app.main import crear_app

SECRETO_DE_PRUEBA = "secreto-de-prueba-con-mas-de-32-caracteres"


@pytest.fixture
def configuracion() -> Configuracion:
    return Configuracion(puerto=8000, jwt_secret=SECRETO_DE_PRUEBA, ruta_base_datos=":memory:")


@pytest.fixture
def cliente(configuracion: Configuracion):
    with TestClient(crear_app(configuracion)) as cliente:
        yield cliente
