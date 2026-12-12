"""Comprueba el cálculo de la versión estable que registra cada integración en main."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(CARPETA_SCRIPTS))

import version_estable  # noqa: E402


def siguiente(etiquetas: str) -> str:
    return version_estable.siguiente_version(etiquetas.splitlines())


@pytest.mark.parametrize(
    ("etiquetas", "esperada"),
    [
        ("", "v1.0.0"),
        ("v1.0.0\n", "v1.0.1"),
        ("v1.0.0\nv1.0.1\nv1.0.2\n", "v1.0.3"),
        ("v1.0.9\nv1.0.10\n", "v1.0.11"),
        ("v1.2.0\nv1.10.0\nv1.9.5\n", "v1.10.1"),
        ("v2.0.0\nv1.5.7\n", "v2.0.1"),
    ],
)
def test_sube_el_parche_de_la_version_mas_alta(etiquetas, esperada):
    assert siguiente(etiquetas) == esperada


@pytest.mark.parametrize("ajenas", ["v1.0\n", "v1.0.0-rc1\n", "1.0.0\n", "version-1\n", "vx.y.z\n", " \n"])
def test_ignora_las_etiquetas_que_no_son_versiones(ajenas):
    assert siguiente(ajenas) == "v1.0.0"
    assert siguiente(ajenas + "v1.0.4\n") == "v1.0.5"


def test_la_linea_de_comandos_lee_las_etiquetas_de_la_entrada():
    resultado = subprocess.run(
        [sys.executable, str(CARPETA_SCRIPTS / "version_estable.py")],
        input="v1.0.0\nv1.0.1\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=10,
        check=True,
    )

    assert resultado.stdout == "v1.0.2\n"
