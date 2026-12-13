"""Comprueba el código de salida que consume GitHub Actions."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validar_ramas.py"
REPOSITORIO = 123


def evento(origen: str, destino: str, repo_origen: int = REPOSITORIO) -> dict:
    return {
        "action": "opened",
        "pull_request": {
            "head": {"ref": origen, "repo": {"id": repo_origen}},
            "base": {"ref": destino, "repo": {"id": REPOSITORIO}},
        },
    }


def ejecutar(ruta: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(ruta)],
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=False,
        timeout=10,
    )


def guardar_evento(tmp_path: Path, datos: dict) -> Path:
    archivo = tmp_path / "evento.json"
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    return archivo


@pytest.mark.parametrize(
    ("origen", "destino", "esperado"),
    [
        ("feature/t31-validar-ramas", "dev", 0),
        ("feature/t31-validar-ramas", "test", 1),  # E03
        ("feature/t31-validar-ramas", "main", 1),  # E04
        ("dev", "dev", 1),
        ("dev", "test", 0),
        ("dev", "main", 1),  # E05
        ("test", "dev", 1),
        ("test", "test", 1),
        ("test", "main", 0),
        ("main", "dev", 1),
        ("main", "test", 1),
        ("main", "main", 1),
        ("bugfix/ajuste", "dev", 1),
        ("develop", "test", 1),
        ("feature/", "dev", 1),
        ("Feature/ajuste", "dev", 1),
        ("feature/ajuste", "DEV", 1),
        ("feature/ajuste", "release", 1),
        ("feature/ajuste", "feature/otra", 1),
        ("feature/equipo/ajuste", "dev", 0),
    ],
)
def test_valida_origen_y_destino(tmp_path: Path, origen: str, destino: str, esperado: int) -> None:
    resultado = ejecutar(guardar_evento(tmp_path, evento(origen, destino)))

    assert resultado.returncode == esperado
    mensaje = resultado.stdout if esperado == 0 else resultado.stderr
    assert ("Integración permitida" if esperado == 0 else "Integración bloqueada") in mensaje
    assert f"{origen!r} a {destino!r}" in mensaje


@pytest.mark.parametrize(
    ("origen", "destino", "esperado"),
    [("feature/ajuste", "dev", 0), ("dev", "test", 1), ("test", "main", 1)],
)
def test_las_promociones_exigen_el_mismo_repositorio(tmp_path: Path, origen: str, destino: str, esperado: int) -> None:
    resultado = ejecutar(guardar_evento(tmp_path, evento(origen, destino, repo_origen=456)))

    assert resultado.returncode == esperado


@pytest.mark.parametrize(
    "datos",
    [
        {},
        evento("", "dev"),
        evento("feature/ajuste", ""),
        {"pull_request": {"head": {"ref": "dev", "repo": None}, "base": {"ref": "test", "repo": {"id": 123}}}},
        {"pull_request": {"head": {"ref": "dev", "repo": {"id": 0}}, "base": {"ref": "test", "repo": {"id": 123}}}},
    ],
)
def test_bloquea_evento_sin_referencias_validas(tmp_path: Path, datos: dict) -> None:
    resultado = ejecutar(guardar_evento(tmp_path, datos))

    assert resultado.returncode == 1
    assert "no contiene ramas y repositorios válidos" in resultado.stderr


def test_bloquea_archivo_ausente_o_json_invalido(tmp_path: Path) -> None:
    archivo = tmp_path / "evento.json"
    assert ejecutar(archivo).returncode == 1

    archivo.write_text("{", encoding="utf-8")
    assert ejecutar(archivo).returncode == 1
