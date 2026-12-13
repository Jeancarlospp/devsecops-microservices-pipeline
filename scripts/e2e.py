#!/usr/bin/env python3
"""Levanta la tienda completa, ejecuta sus pruebas e2e y elimina datos y contenedores."""

from __future__ import annotations

import http.client
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SERVICIOS_PYTHON = RAIZ / "services" / "productos"
PYTHON_PRUEBAS = (
    SERVICIOS_PYTHON
    / ".venv"
    / ("Scripts" if os.name == "nt" else "bin")
    / ("python.exe" if os.name == "nt" else "python")
)
URLS_SALUD = ((3001, "/health"), (8000, "/health"), (3002, "/health"))


def puertos_ocupados() -> list[int]:
    """Puertos de la tienda ya ocupados; se comprueba antes del build para no esperar minutos a que compose falle."""
    ocupados = []
    for puerto, _ruta in URLS_SALUD:
        try:
            with socket.create_connection(("127.0.0.1", puerto), timeout=0.5):
                ocupados.append(puerto)
        except OSError:
            pass
    return ocupados


def ejecutar(comando: list[str], entorno: dict[str, str]) -> int:
    print("$ " + " ".join(comando), flush=True)
    return subprocess.run(comando, cwd=RAIZ, env=entorno, check=False).returncode


def esperar_salud(entorno: dict[str, str], proyecto: str, limite_segundos: int = 120) -> bool:
    fin = time.monotonic() + limite_segundos
    pendientes = set(URLS_SALUD)
    while pendientes and time.monotonic() < fin:
        for puerto, ruta in tuple(pendientes):
            conexion = http.client.HTTPConnection("127.0.0.1", puerto, timeout=2)
            try:
                conexion.request("GET", ruta)
                if conexion.getresponse().status == 200:
                    pendientes.remove((puerto, ruta))
            except OSError:
                pass
            finally:
                conexion.close()
        if pendientes:
            time.sleep(2)
    if pendientes:
        print(
            "Servicios sin estado saludable: "
            + ", ".join(f"127.0.0.1:{puerto}{ruta}" for puerto, ruta in sorted(pendientes)),
            file=sys.stderr,
        )
        argumentos_compose = ["docker", "compose", "--project-name", proyecto, "--env-file", entorno["E2E_ENV_FILE"]]
        ejecutar([*argumentos_compose, "ps"], entorno)
        ejecutar([*argumentos_compose, "logs", "--no-color"], entorno)
        return False
    return True


def main() -> int:
    if not PYTHON_PRUEBAS.is_file():
        print(
            "Falta el entorno de pruebas de productos. Créalo con: "
            "uv venv --python 3.12 services/productos/.venv y "
            'uv pip install --python services/productos/.venv -e "services/productos[dev]"',
            file=sys.stderr,
        )
        return 2

    ocupados = puertos_ocupados()
    if ocupados:
        print(
            "Puertos ya en uso en 127.0.0.1: " + ", ".join(map(str, ocupados)) + ". "
            "Detén el proceso o contenedor que los usa y vuelve a ejecutar las pruebas e2e.",
            file=sys.stderr,
        )
        return 2

    compose = ["docker", "compose"]
    entorno = os.environ.copy()
    entorno.update(
        {
            "JWT_SECRET": secrets.token_urlsafe(48),
            "ADMIN_EMAIL": f"admin-{uuid.uuid4().hex[:12]}@e2e.local",
            "ADMIN_PASSWORD": secrets.token_urlsafe(24),
        }
    )
    descriptor, env_path = tempfile.mkstemp(prefix="tienda-e2e-", suffix=".env")
    entorno["E2E_ENV_FILE"] = env_path
    entorno["E2E_AUTH_URL"] = "http://127.0.0.1:3001"
    entorno["E2E_PRODUCTOS_URL"] = "http://127.0.0.1:8000"
    entorno["E2E_PEDIDOS_URL"] = "http://127.0.0.1:3002"
    nombre_proyecto = f"tienda-e2e-{uuid.uuid4().hex[:10]}"
    archivos = (
        f"JWT_SECRET={entorno['JWT_SECRET']}\n"
        f"ADMIN_EMAIL={entorno['ADMIN_EMAIL']}\n"
        f"ADMIN_PASSWORD={entorno['ADMIN_PASSWORD']}\n"
    )
    codigo = 1
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as archivo:
            archivo.write(archivos)
        args_compose = [*compose, "--project-name", nombre_proyecto, "--env-file", env_path]
        codigo = ejecutar([*args_compose, "up", "--build", "--detach"], entorno)
        if codigo == 0:
            if esperar_salud(entorno, nombre_proyecto):
                codigo = ejecutar(
                    [str(PYTHON_PRUEBAS), "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/e2e"], entorno
                )
            else:
                codigo = 1
    except OSError as error:
        print(f"No se pudo ejecutar el entorno e2e: {error}", file=sys.stderr)
        codigo = 2
    finally:
        limpieza = subprocess.run(
            [
                *compose,
                "--project-name",
                nombre_proyecto,
                "--env-file",
                env_path,
                "down",
                "--volumes",
                "--remove-orphans",
            ],
            cwd=RAIZ,
            env=entorno,
            check=False,
        )
        Path(env_path).unlink(missing_ok=True)
        if limpieza.returncode != 0:
            print("No se pudo completar docker compose down -v.", file=sys.stderr)
            codigo = codigo or limpieza.returncode
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
