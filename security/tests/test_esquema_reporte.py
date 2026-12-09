"""El reporte JSON cumple security/esquema-reporte.json en todos sus casos (sección 4.3, requisito 7)."""

import copy
import json

import pytest
from conftest import CARPETA_SECURITY, FIXTURES, ejecutar_vulnminer
from jsonschema import Draft202012Validator

ESQUEMA = json.loads((CARPETA_SECURITY / "esquema-reporte.json").read_text(encoding="utf-8"))
VALIDADOR = Draft202012Validator(ESQUEMA)
RESULTADO_POR_CODIGO = {0: "APROBADO", 1: "RECHAZADO", 2: "ERROR"}


def errores(reporte: dict) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in VALIDADOR.iter_errors(reporte)]


@pytest.fixture(scope="module")
def reporte_vulnerable(tmp_path_factory):
    """Un solo escaneo compartido por las pruebas que alteran el reporte."""
    salida = tmp_path_factory.mktemp("reporte")
    ejecutar_vulnminer("scan", str(FIXTURES / "vulnerable"), "--format", "json", "--output", str(salida), "-q")
    return json.loads((salida / "analisis.json").read_text(encoding="utf-8"))


def test_el_esquema_es_valido():
    Draft202012Validator.check_schema(ESQUEMA)


@pytest.mark.parametrize(
    ("fixture", "extra"),
    [
        ("limpio", ()),
        ("vulnerable", ()),
        ("limpio", ("--base", "HEAD")),
        ("limpio", ("--modelo", "no-existe.joblib")),
    ],
    ids=["aprobado", "rechazado", "modo-diff", "error"],
)
def test_reporte_cumple_el_esquema_y_coincide_con_el_codigo_de_salida(escanear, fixture, extra):
    proceso, reporte = escanear(fixture, *extra)

    assert errores(reporte) == []
    assert reporte["resultado_general"] == RESULTADO_POR_CODIGO[proceso.returncode]


@pytest.mark.parametrize(
    "romper",
    [
        lambda r: r.pop("commit"),
        lambda r: r.update(resultado_general="DESCONOCIDO"),
        lambda r: r["hallazgos"][0].pop("categoria"),
        lambda r: r["hallazgos"][0].update(confianza=1.5),
        lambda r: r["resumen"]["por_severidad"].pop("Crítica"),
    ],
    ids=[
        "sin-commit",
        "resultado-invalido",
        "hallazgo-sin-categoria",
        "confianza-fuera-de-rango",
        "resumen-incompleto",
    ],
)
def test_el_esquema_rechaza_reportes_incompletos(reporte_vulnerable, romper):
    roto = copy.deepcopy(reporte_vulnerable)

    romper(roto)

    assert errores(roto)
