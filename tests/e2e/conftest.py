"""Cliente común para las pruebas reales de la tienda levantada con Compose."""

import os

import httpx2
import pytest

AUTH_URL = os.environ.get("E2E_AUTH_URL", "http://127.0.0.1:3001")
PRODUCTOS_URL = os.environ.get("E2E_PRODUCTOS_URL", "http://127.0.0.1:8000")
PEDIDOS_URL = os.environ.get("E2E_PEDIDOS_URL", "http://127.0.0.1:3002")


@pytest.fixture(scope="session")
def cliente_http():
    with httpx2.Client(timeout=10) as cliente:
        yield cliente


@pytest.fixture(scope="session")
def administrador(cliente_http):
    email = os.environ["ADMIN_EMAIL"]
    password = os.environ["ADMIN_PASSWORD"]
    respuesta = cliente_http.post(f"{AUTH_URL}/auth/login", json={"email": email, "password": password})
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["access_token"]


def registrar_y_autenticar(cliente_http, email: str, password: str) -> str:
    registro = cliente_http.post(f"{AUTH_URL}/auth/registro", json={"email": email, "password": password})
    assert registro.status_code == 201, registro.text
    login = cliente_http.post(f"{AUTH_URL}/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200, login.text
    return login.json()["access_token"]


@pytest.fixture(scope="session")
def cliente_uno(cliente_http):
    return registrar_y_autenticar(cliente_http, "ana@e2e.tienda.local", "clave-e2e-ana-segura")


@pytest.fixture(scope="session")
def cliente_dos(cliente_http):
    return registrar_y_autenticar(cliente_http, "luis@e2e.tienda.local", "clave-e2e-luis-segura")
