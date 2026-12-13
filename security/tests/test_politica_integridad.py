"""Política de bloqueo (--fail-on) e integridad del modelo (sección 4.3, requisitos 8 y 9; 4.2 política 9; E08)."""

import json

import pytest
from conftest import FIXTURES
from vulnminer import ErrorVulnminer, analizador, cli
from vulnminer.modelo import ModeloVulnminer, leer_modelo_verificado, registrar_huella, ruta_huella


@pytest.mark.parametrize(
    ("politica", "bloquean"),
    [
        ("cualquiera", ["Baja", "Media", "Alta", "Crítica"]),
        ("baja", ["Baja", "Media", "Alta", "Crítica"]),
        ("media", ["Media", "Alta", "Crítica"]),
        ("alta", ["Alta", "Crítica"]),
        ("critica", ["Crítica"]),
    ],
)
def test_bloquean_los_hallazgos_desde_la_severidad_minima_de_la_politica(politica, bloquean):
    hallazgos = [{"severidad": s} for s in ("Baja", "Media", "Alta", "Crítica")]

    total = cli._marcar_bloqueantes(hallazgos, politica)

    assert [h["severidad"] for h in hallazgos if h["bloqueante"]] == bloquean
    assert total == len(bloquean)


def test_la_politica_por_defecto_bloquea_cualquier_hallazgo(escaneo):
    proceso, reporte = escaneo("vulnerable")

    assert proceso.returncode == 1
    assert reporte["politica"] == "cualquiera"
    assert reporte["hallazgos_bloqueantes"] == reporte["total_hallazgos"] > 0
    assert all(h["bloqueante"] for h in reporte["hallazgos"])


def test_hallazgos_por_debajo_de_la_politica_no_bloquean_el_merge(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    monkeypatch.setattr(analizador, "estimar", lambda *_args: ("Media", "severidad fijada por la prueba"))

    salida = cli.main(
        ["scan", str(FIXTURES / "vulnerable"), "--fail-on", "alta", "--format", "json", "--output", str(tmp_path)]
    )

    capsys.readouterr()
    reporte = json.loads((tmp_path / "analisis.json").read_text(encoding="utf-8"))
    assert salida == 0
    assert reporte["resultado_general"] == "APROBADO"
    assert reporte["total_hallazgos"] > 0
    assert reporte["hallazgos_bloqueantes"] == 0
    assert not any(h["bloqueante"] for h in reporte["hallazgos"])


@pytest.fixture
def modelo_falso(tmp_path):
    """Archivo con su huella registrada; las pruebas lo alteran después."""
    ruta = tmp_path / "modelo.joblib"
    ruta.write_bytes(b"contenido original")
    registrar_huella(ruta)
    return ruta


def test_modelo_alterado_termina_con_2_y_reporte_error(escanear, modelo_falso):
    modelo_falso.write_bytes(b"contenido alterado")

    proceso, reporte = escanear("limpio", "--modelo", str(modelo_falso))

    assert proceso.returncode == 2
    assert "modelo alterado" in proceso.stderr
    assert reporte["resultado_general"] == "ERROR"


@pytest.mark.parametrize(
    ("alterar", "mensaje"),
    [
        (lambda m: ruta_huella(m).unlink(), "no tiene huella registrada"),
        (lambda m: ruta_huella(m).write_text("no-es-un-sha256\n"), "no es un SHA256 válido"),
        (lambda m: ruta_huella(m).write_text("x", encoding="utf-16"), "no está en UTF-8"),
    ],
    ids=["sin-huella", "huella-invalida", "huella-utf16"],
)
def test_sin_huella_valida_no_se_carga(modelo_falso, alterar, mensaje):
    alterar(modelo_falso)

    with pytest.raises(ErrorVulnminer, match=mensaje):
        leer_modelo_verificado(modelo_falso)


def test_un_modelo_alterado_nunca_se_deserializa(modelo_falso, monkeypatch):
    modelo_falso.write_bytes(b"contenido alterado")

    def no_deberia_cargarse(_ruta):
        raise AssertionError("se intentó deserializar un modelo sin verificar")

    monkeypatch.setattr(ModeloVulnminer, "cargar", staticmethod(no_deberia_cargarse))

    with pytest.raises(ErrorVulnminer, match="modelo alterado"):
        analizador.cargar_modelo(modelo_falso)


def test_acepta_una_huella_guardada_con_bom_desde_windows(modelo_falso):
    huella = ruta_huella(modelo_falso)
    huella.write_text(huella.read_text(encoding="utf-8"), encoding="utf-8-sig")

    assert leer_modelo_verificado(modelo_falso) == b"contenido original"


def test_guardar_un_modelo_registra_su_huella(tmp_path):
    ruta = tmp_path / "reentrenado.joblib"

    ModeloVulnminer.guardar({"modelo": "de prueba"}, ruta)

    assert leer_modelo_verificado(ruta) == ruta.read_bytes()


def test_la_consola_muestra_el_resultado_y_la_politica(escaneo):
    proceso, _ = escaneo("vulnerable")

    assert "Resultado: RECHAZADO (política cualquiera: 2 hallazgo(s) bloqueante(s))" in proceso.stdout
