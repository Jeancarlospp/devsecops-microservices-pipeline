"""Comprueba el control de seguridad, el check obligatorio que agrega los controles de la Tabla 2 del enunciado."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(CARPETA_SCRIPTS))

import control_seguridad  # noqa: E402

JOBS = tuple(control_seguridad.CONTROLES)


def resultados(cambios: dict[str, str | None] | None = None) -> dict:
    """Resultado de cada job como lo entrega toJSON(needs); por defecto todos en success, None quita el job."""
    estados = {job: "success" for job in JOBS} | (cambios or {})
    return {job: {"result": estado} for job, estado in estados.items() if estado is not None}


def fallidos(destino: str, cambios: dict[str, str | None] | None = None) -> list[str]:
    return [job for job, _, ok in control_seguridad.evaluar(resultados(cambios), destino) if not ok]


def ejecutar(destino: str, entrada: dict | str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CARPETA_SCRIPTS / "control_seguridad.py"), "--destino", destino],
        input=entrada if isinstance(entrada, str) else json.dumps(entrada),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=10,
        check=False,
    )


@pytest.mark.parametrize("destino", ["dev", "test", "main"])
def test_todo_en_verde_habilita_el_merge(destino):
    assert fallidos(destino) == []


@pytest.mark.parametrize(
    ("destino", "omitidos"),
    [("dev", ["e2e", "validacion-final"]), ("test", ["validacion-final"])],
)
def test_los_controles_que_no_aplican_a_la_etapa_no_bloquean(destino, omitidos):
    evaluacion = control_seguridad.evaluar(resultados(dict.fromkeys(omitidos, "skipped")), destino)

    assert all(ok for *_, ok in evaluacion)
    assert [job for job, resultado, _ in evaluacion if resultado == f"no aplica hacia {destino}"] == omitidos


@pytest.mark.parametrize(
    ("destino", "job"),
    [
        ("test", "e2e"),
        ("main", "e2e"),
        ("main", "validacion-final"),
        ("dev", "analisis-vulnminer"),
        ("dev", "build-pruebas"),
    ],
)
def test_un_control_omitido_indebidamente_bloquea(destino, job):
    assert fallidos(destino, {job: "skipped"}) == [job]


@pytest.mark.parametrize("estado", ["failure", "cancelled"])
@pytest.mark.parametrize("job", JOBS)
def test_un_control_fallido_o_cancelado_bloquea(job, estado):
    assert job in fallidos("main", {job: estado})


def test_un_job_que_falta_en_el_pipeline_bloquea():
    """Si un PR quita un job del workflow, el control lo detecta: la lista de controles sale de dev, no del PR."""
    evaluacion = control_seguridad.evaluar(resultados({"validacion-final": None}), "main")

    assert ("validacion-final", "no ejecutado", False) in evaluacion


def test_validar_ramas_fallido_bloquea_aunque_el_resto_se_omita():
    cambios = {"validar-ramas": "failure"} | dict.fromkeys(JOBS[1:], "skipped")
    resultado = ejecutar("main", resultados(cambios))

    assert resultado.returncode == 1
    assert resultado.stderr.count("::error::") == len(JOBS)
    assert "El merge queda bloqueado" in resultado.stdout


def test_la_linea_de_comandos_aprueba_con_todo_en_verde():
    resultado = ejecutar("dev", resultados({"e2e": "skipped", "validacion-final": "skipped"}))

    assert resultado.returncode == 0
    assert "Todos los controles obligatorios se cumplieron" in resultado.stdout


@pytest.mark.parametrize("entrada", ["", "no es json", "[]", '{"validar-ramas": "success"}'])
def test_una_entrada_invalida_bloquea(entrada):
    assert ejecutar("dev", entrada).returncode == 1
