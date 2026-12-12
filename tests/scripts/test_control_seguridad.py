"""Comprueba el control de seguridad, el check obligatorio que agrega los controles de la Tabla 2 del enunciado."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "control_seguridad.py"
JOBS = ("validar-ramas", "build-pruebas", "pruebas-herramientas", "analisis-vulnminer", "e2e", "validacion-final")


def resultados(**cambios: str | None) -> dict:
    """Resultado de cada job como lo entrega toJSON(needs); por defecto todos en success."""
    base = {job: "success" for job in JOBS}
    base.update({job.replace("_", "-"): resultado for job, resultado in cambios.items()})
    return {job: {"result": resultado, "outputs": {}} for job, resultado in base.items() if resultado is not None}


def ejecutar(destino: str, entrada: dict | str) -> subprocess.CompletedProcess[str]:
    texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--destino", destino],
        input=texto,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=10,
        check=False,
    )


@pytest.mark.parametrize("destino", ["dev", "test", "main"])
def test_todo_en_verde_habilita_el_merge(destino):
    resultado = ejecutar(destino, resultados())

    assert resultado.returncode == 0
    assert "Todos los controles obligatorios se cumplieron" in resultado.stdout


@pytest.mark.parametrize(
    ("destino", "omitidos"),
    [
        ("dev", {"e2e": "skipped", "validacion_final": "skipped"}),
        ("test", {"validacion_final": "skipped"}),
    ],
)
def test_los_controles_que_no_aplican_a_la_etapa_no_bloquean(destino, omitidos):
    resultado = ejecutar(destino, resultados(**omitidos))

    assert resultado.returncode == 0
    assert f"no aplica hacia {destino}" in resultado.stdout


@pytest.mark.parametrize(
    ("destino", "job"),
    [
        ("test", "e2e"),
        ("main", "e2e"),
        ("main", "validacion_final"),
        ("dev", "analisis_vulnminer"),
        ("dev", "build_pruebas"),
    ],
)
def test_un_control_omitido_indebidamente_bloquea(destino, job):
    resultado = ejecutar(destino, resultados(**{job: "skipped"}))

    assert resultado.returncode == 1
    assert f"::error::El control obligatorio {job.replace('_', '-')} no se cumplió" in resultado.stderr


@pytest.mark.parametrize("estado", ["failure", "cancelled"])
@pytest.mark.parametrize("job", ["validar_ramas", "build_pruebas", "pruebas_herramientas", "analisis_vulnminer"])
def test_un_control_fallido_o_cancelado_bloquea(job, estado):
    resultado = ejecutar("dev", resultados(**{job: estado}, e2e="skipped", validacion_final="skipped"))

    assert resultado.returncode == 1
    assert "El merge queda bloqueado" in resultado.stdout


def test_un_job_que_falta_en_el_pipeline_bloquea():
    """Si un PR quita un job del workflow, el control lo detecta: la lista de controles sale de dev, no del PR."""
    resultado = ejecutar("main", resultados(validacion_final=None))

    assert resultado.returncode == 1
    assert "no ejecutado" in resultado.stdout


@pytest.mark.parametrize("entrada", ["", "no es json", "[]", '{"validar-ramas": "success"}'])
def test_una_entrada_invalida_bloquea(entrada):
    assert ejecutar("dev", entrada).returncode == 1


def test_validar_ramas_fallido_bloquea_aunque_el_resto_se_omita():
    omitidos = {job.replace("-", "_"): "skipped" for job in JOBS[1:]}
    resultado = ejecutar("main", resultados(validar_ramas="failure", **omitidos))

    assert resultado.returncode == 1
    assert resultado.stderr.count("::error::") == len(JOBS)
