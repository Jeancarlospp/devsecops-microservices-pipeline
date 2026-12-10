"""Dependencias de seguridad sobre una app mínima; las rutas reales se prueban en test_productos_auth.py."""

from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.seguridad import SoloAdmin, SoloCliente, Usuario, usuario_actual
from tests.conftest import bearer, firmar_token


@pytest.fixture
def cliente(configuracion):
    app = FastAPI()
    app.state.configuracion = configuracion

    @app.get("/autenticado")
    def autenticado(usuario: Annotated[Usuario, Depends(usuario_actual)]) -> dict:
        return {"id": usuario.id, "rol": usuario.rol}

    @app.get("/solo-admin")
    def solo_admin(_usuario: SoloAdmin) -> dict:
        return {}

    @app.get("/solo-cliente")
    def solo_cliente(_usuario: SoloCliente) -> dict:
        return {}

    with TestClient(app) as cliente:
        yield cliente


def test_token_valido_entrega_el_usuario(cliente):
    respuesta = cliente.get("/autenticado", headers=bearer("cliente", "7"))
    assert respuesta.json() == {"id": 7, "rol": "cliente"}


def test_acepta_el_esquema_bearer_sin_distinguir_mayusculas(cliente):
    assert cliente.get("/autenticado", headers={"Authorization": f"bearer {firmar_token()}"}).status_code == 200


@pytest.mark.parametrize(
    "cabecera",
    [
        pytest.param({}, id="sin cabecera"),
        pytest.param({"Authorization": f"Basic {firmar_token()}"}, id="esquema Basic"),
        pytest.param({"Authorization": "Bearer "}, id="Bearer sin token"),
        pytest.param({"Authorization": f"Bearer {firmar_token()} extra"}, id="texto extra"),
        pytest.param({"Authorization": "Bearer no-es-un-jwt"}, id="token mal formado"),
    ],
)
def test_sin_token_valido_responde_401(cliente, cabecera):
    respuesta = cliente.get("/autenticado", headers=cabecera)
    assert respuesta.status_code == 401
    assert respuesta.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(("ruta", "rol"), [("/solo-admin", "admin"), ("/solo-cliente", "cliente")])
def test_el_rol_requerido_pasa(cliente, ruta, rol):
    assert cliente.get(ruta, headers=bearer(rol)).status_code == 200


@pytest.mark.parametrize(("ruta", "rol"), [("/solo-admin", "cliente"), ("/solo-cliente", "admin")])
def test_otro_rol_responde_403(cliente, ruta, rol):
    assert cliente.get(ruta, headers=bearer(rol)).status_code == 403


def test_sin_token_responde_401_y_no_403(cliente):
    assert cliente.get("/solo-admin").status_code == 401
