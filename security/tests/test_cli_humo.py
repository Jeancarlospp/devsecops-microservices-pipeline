"""Pruebas de humo: el motor incorporado carga el modelo y clasifica como en el Laboratorio 1."""

import hashlib

from conftest import CARPETA_SECURITY, ejecutar_vulnminer

CATEGORIAS_VALIDAS_PREFIJOS = ("A0", "A10", "API")


def codigos_categoria(hallazgo: dict) -> list[str]:
    categorias = (hallazgo.get("owasp_top10") or []) + (hallazgo.get("owasp_api") or [])
    return [c["codigo"] for c in categorias]


def test_info_muestra_el_modelo_entrenado():
    proceso = ejecutar_vulnminer("info")

    assert proceso.returncode == 0, proceso.stderr
    assert "Detector:" in proceso.stdout
    assert "umbral 0.35" in proceso.stdout


def test_huella_del_modelo_coincide_con_la_registrada():
    carpeta = CARPETA_SECURITY / "vulnminer" / "modelos"
    esperada = (carpeta / "vulnminer.joblib.sha256").read_text(encoding="utf-8").split()[0]

    actual = hashlib.sha256((carpeta / "vulnminer.joblib").read_bytes()).hexdigest()

    assert actual == esperada


def test_proyecto_vulnerable_reporta_inyeccion_y_deserializacion(escanear):
    proceso, reporte = escanear("vulnerable")

    assert proceso.returncode == 0, proceso.stderr
    categorias_por_archivo = {h["archivo"]: codigos_categoria(h) for h in reporte["hallazgos"]}
    assert "A05:2025" in categorias_por_archivo["servicio-demo/buscar.js"]
    assert "A08:2025" in categorias_por_archivo["servicio-demo/app.py"]


def test_hallazgos_tienen_los_campos_que_exige_el_enunciado(escanear):
    _, reporte = escanear("vulnerable")

    for hallazgo in reporte["hallazgos"]:
        assert hallazgo["microservicio"]
        assert hallazgo["archivo"]
        assert hallazgo["linea"] >= 1
        assert hallazgo["severidad"]
        assert hallazgo["descripcion"]
        assert 0 <= hallazgo["confianza"] <= 1
        assert hallazgo["recomendacion"]
        assert all(c.startswith(CATEGORIAS_VALIDAS_PREFIJOS) for c in codigos_categoria(hallazgo))


def test_proyecto_limpio_no_reporta_hallazgos(escanear):
    proceso, reporte = escanear("limpio")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["resumen"]["archivos_analizados"] == 1
    assert reporte["hallazgos"] == []
