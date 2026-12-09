"""Reporte JSON (sección 4.3, requisito 7): datos de la integración y resultado general del análisis."""

import functools
import json
import subprocess

from conftest import CARPETA_SECURITY, FIXTURES
from vulnminer import cli, reportes
from vulnminer.analizador import _categoria_principal
from vulnminer.catalogo import PENDIENTE


@functools.cache
def commit_actual() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=CARPETA_SECURITY, capture_output=True, text=True, check=True
    ).stdout.strip()


def test_analisis_sin_hallazgos_queda_aprobado_con_el_commit_local(escaneo):
    proceso, reporte = escaneo("limpio")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["resultado_general"] == "APROBADO"
    assert reporte["total_hallazgos"] == 0
    assert reporte["politica"] == "cualquiera"
    assert reporte["commit"] == commit_actual()
    assert reporte["pull_request"] is None


def test_analisis_con_hallazgos_queda_rechazado(escaneo):
    proceso, reporte = escaneo("vulnerable")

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


def test_si_el_analisis_falla_deja_un_reporte_con_resultado_error(escaneo):
    proceso, reporte = escaneo("limpio", "--modelo", "no-existe.joblib")

    assert proceso.returncode == 2
    assert reporte["resultado_general"] == "ERROR"
    assert reporte["total_hallazgos"] is None
    assert "no se encontró el modelo" in reporte["error"]
    assert reporte["commit"] == commit_actual()


def test_cada_hallazgo_tiene_la_categoria_de_mayor_probabilidad(escaneo):
    _, reporte = escaneo("vulnerable")

    for hallazgo in reporte["hallazgos"]:
        candidatas = hallazgo["owasp_top10"] + hallazgo["owasp_api"]
        assert hallazgo["categoria"] in candidatas
        assert hallazgo["categoria"]["probabilidad"] == max(c["probabilidad"] for c in candidatas)


def test_sin_categoria_asignada_queda_pendiente_de_revision():
    a05 = {"codigo": "A05:2025", "nombre": "Inyección", "probabilidad": 0.4}
    api1 = {"codigo": "API1:2023", "nombre": "BOLA", "probabilidad": 0.9}

    assert _categoria_principal([], [])["codigo"] == PENDIENTE
    assert _categoria_principal([a05], [api1]) == api1


def test_resumen_incluye_todas_las_severidades_y_microservicios_aunque_esten_en_cero(escaneo):
    _, reporte = escaneo("limpio")

    resumen = reporte["resumen"]
    assert resumen["por_severidad"] == {"Crítica": 0, "Alta": 0, "Media": 0, "Baja": 0}
    assert resumen["por_microservicio"] == {m["nombre"]: 0 for m in reporte["microservicios"]}
    assert resumen["por_microservicio"]


def test_un_evento_de_pull_request_malformado_no_interrumpe_el_analisis(escanear, tmp_path):
    evento = tmp_path / "evento.json"
    evento.write_text(json.dumps({"pull_request": {"number": 3, "head": "no-es-un-objeto"}}), encoding="utf-8")

    proceso, reporte = escanear("limpio", entorno={"GITHUB_EVENT_PATH": str(evento)})

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["pull_request"] == 3
    assert reporte["commit"] is None


def test_el_reporte_de_error_reemplaza_los_reportes_de_una_ejecucion_anterior(escanear, tmp_path):
    escanear("limpio", "--format", "json,html")

    escanear("limpio", "--modelo", "no-existe.joblib")

    assert not (tmp_path / "analisis.html").exists()
    reporte = json.loads((tmp_path / "analisis.json").read_text(encoding="utf-8"))
    assert reporte["resultado_general"] == "ERROR"


def test_cualquier_fallo_posterior_deja_el_reporte_en_error_como_el_codigo_de_salida(tmp_path, monkeypatch, capsys):
    def falla(*_args, **_kwargs):
        raise OSError("disco lleno")

    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    monkeypatch.setattr(reportes, "escribir_html", falla)

    codigo = cli.main(["scan", str(FIXTURES / "limpio"), "--format", "json,html", "--output", str(tmp_path), "-q"])

    capsys.readouterr()
    reporte = json.loads((tmp_path / "analisis.json").read_text(encoding="utf-8"))
    assert codigo == 2
    assert reporte["resultado_general"] == "ERROR"
    assert "disco lleno" in reporte["error"]
