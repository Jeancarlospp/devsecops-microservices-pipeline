"""Fixtures compartidas: configuración de prueba, cliente HTTP y tokens."""

import time

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.configuracion import Configuracion
from app.main import crear_app
from app.repositorio import DatosProducto, ProductosRepositorio

SECRETO_DE_PRUEBA = "secreto-de-prueba-con-mas-de-32-caracteres"


def claims_de(rol="cliente", sub="1", **cambios) -> dict:
    """Claims válidos de auth (15 minutos) con los cambios indicados."""
    return {"sub": sub, "email": "ana@correo.com", "rol": rol, "exp": int(time.time()) + 900, **cambios}


def firmar_token(claims: dict | None = None, secreto: str = SECRETO_DE_PRUEBA, algoritmo: str = "HS256") -> str:
    return jwt.encode(claims_de() if claims is None else claims, secreto, algorithm=algoritmo)


def bearer(rol="cliente", sub="1") -> dict[str, str]:
    """Cabecera Authorization con un token válido del rol indicado."""
    return {"Authorization": f"Bearer {firmar_token(claims_de(rol, sub))}"}


@pytest.fixture
def configuracion() -> Configuracion:
    return Configuracion(puerto=8000, jwt_secret=SECRETO_DE_PRUEBA, ruta_base_datos=":memory:")


@pytest.fixture
def cliente(configuracion: Configuracion):
    with TestClient(crear_app(configuracion)) as cliente:
        yield cliente


@pytest.fixture
def crear_producto(cliente):
    """Inserta un producto directamente en la base de la app y devuelve su id."""

    def crear(nombre="Teclado", descripcion="Mecánico, USB", precio_centavos=4550, stock=12) -> int:
        with Session(cliente.app.state.motor) as sesion:
            datos = DatosProducto(nombre, descripcion, precio_centavos, stock)
            return ProductosRepositorio(sesion).crear(datos).id

    return crear
