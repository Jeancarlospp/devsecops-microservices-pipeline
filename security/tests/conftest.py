"""Utilidades compartidas por las pruebas del motor vulnminer."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA_SECURITY = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"

# Permite importar el paquete en las pruebas que llaman a la CLI dentro del mismo proceso.
sys.path.insert(0, str(CARPETA_SECURITY))


def ejecutar_vulnminer(*argumentos: str, entorno: dict | None = None) -> subprocess.CompletedProcess:
    """Ejecuta ``python -m vulnminer`` como lo hará el pipeline.

    Se quita ``GITHUB_EVENT_PATH`` para que el resultado no cambie cuando las pruebas corren en GitHub Actions;
    las pruebas que simulan un Pull Request lo pasan en ``entorno``.
    """
    variables = {k: v for k, v in os.environ.items() if k != "GITHUB_EVENT_PATH"}
    return subprocess.run(
        [sys.executable, "-m", "vulnminer", *argumentos],
        cwd=CARPETA_SECURITY,
        env={**variables, **(entorno or {})},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
    )


def escanear_en(salida: Path, nombre_fixture: str, *extra: str, entorno: dict | None = None):
    """Escanea un fixture dejando el reporte en ``salida`` y devuelve (proceso, reporte JSON o None)."""
    proceso = ejecutar_vulnminer(
        "scan",
        str(FIXTURES / nombre_fixture),
        "--format",
        "json",
        "--output",
        str(salida),
        "-q",
        *extra,
        entorno=entorno,
    )
    reporte = salida / "analisis.json"
    return proceso, json.loads(reporte.read_text(encoding="utf-8")) if reporte.exists() else None


@pytest.fixture
def escanear(tmp_path):
    """Escanea en la carpeta temporal de la prueba (para pruebas que dependen de esa carpeta o del entorno)."""

    def _escanear(nombre_fixture: str, *extra: str, entorno: dict | None = None):
        return escanear_en(tmp_path, nombre_fixture, *extra, entorno=entorno)

    return _escanear


@pytest.fixture(scope="session")
def escaneo(tmp_path_factory):
    """Como ``escanear``, pero reutiliza el resultado entre pruebas: solo para pruebas que únicamente leen."""
    hechos = {}

    def _escaneo(nombre_fixture: str, *extra: str):
        clave = (nombre_fixture, *extra)
        if clave not in hechos:
            hechos[clave] = escanear_en(tmp_path_factory.mktemp("escaneo"), nombre_fixture, *extra)
        return hechos[clave]

    return _escaneo
