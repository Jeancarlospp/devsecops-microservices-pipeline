"""Reporte JSON (sección 4.3, requisito 7): datos de la integración y resultado general del análisis."""

import json
import subprocess

from conftest import CARPETA_SECURITY


def commit_actual() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=CARPETA_SECURITY, capture_output=True, text=True, check=True
    ).stdout.strip()


def test_analisis_sin_hallazgos_queda_aprobado_con_el_commit_local(escanear):
    proceso, reporte = escanear("limpio")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["resultado_general"] == "APROBADO"
    assert reporte["total_hallazgos"] == 0
    assert reporte["politica"] == "cualquiera"
    assert reporte["commit"] == commit_actual()
    assert reporte["pull_request"] is None


def test_analisis_con_hallazgos_queda_rechazado(escanear):
    proceso, reporte = escanear("vulnerable")

    assert proceso.returncode == 1, proceso.stderr
    assert reporte["resultado_general"] == "RECHAZADO"
    assert reporte["total_hallazgos"] == len(reporte["hallazgos"]) > 0


def test_en_un_pull_request_usa_los_datos_del_evento(escanear, tmp_path):
    evento = tmp_path / "evento.json"
    evento.write_text(
        json.dumps(
            {
                "pull_request": {
                    "number": 25,
                    "head": {"sha": "a8c42f1d0e", "ref": "feature/login"},
                    "base": {"ref": "dev"},
                }
            }
        ),
        encoding="utf-8",
    )

    _, reporte = escanear("limpio", entorno={"GITHUB_EVENT_PATH": str(evento)})

    assert reporte["commit"] == "a8c42f1d0e"
    assert reporte["pull_request"] == 25
    assert reporte["rama_origen"] == "feature/login"
    assert reporte["rama_destino"] == "dev"


def test_si_el_analisis_falla_deja_un_reporte_con_resultado_error(escanear):
    proceso, reporte = escanear("limpio", "--modelo", "no-existe.joblib")

    assert proceso.returncode == 2
    assert reporte["resultado_general"] == "ERROR"
    assert reporte["total_hallazgos"] is None
    assert "no se encontró el modelo" in reporte["error"]
    assert reporte["commit"] == commit_actual()
