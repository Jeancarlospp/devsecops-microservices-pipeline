"""Política de bloqueo (--fail-on) e integridad del modelo (sección 4.3, requisitos 8 y 9; 4.2 política 9; E08)."""

import hashlib
import json

import pytest
from conftest import FIXTURES, ejecutar_vulnminer
from vulnminer import analizador, cli
from vulnminer.modelo import ModeloVulnminer


def hallazgo(severidad: str) -> dict:
    return {"severidad": severidad}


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
    hallazgos = [hallazgo(s) for s in ("Baja", "Media", "Alta", "Crítica")]

    total = cli._marcar_bloqueantes(hallazgos, politica)

    assert [h["severidad"] for h in hallazgos if h["bloqueante"]] == bloquean
    assert total == len(bloquean)


def test_la_politica_por_defecto_bloquea_cualquier_hallazgo(escaneo):
    proceso, reporte = escaneo("vulnerable")

    assert proceso.returncode == 1
    assert reporte["politica"] == "cualquiera"
    assert reporte["hallazgos_bloqueantes"] == reporte["total_hallazgos"] > 0
    assert all(h["bloqueante"] for h in reporte["hallazgos"])


@pytest.mark.parametrize(("politica", "codigo", "resultado"), [("media", 1, "RECHAZADO"), ("alta", 0, "APROBADO")])
def test_hallazgos_de_severidad_media_solo_bloquean_si_la_politica_lo_pide(
    politica, codigo, resultado, tmp_path, monkeypatch, capsys
):
    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    monkeypatch.setattr(analizador, "estimar", lambda *_args: ("Media", "severidad fijada por la prueba"))

    salida = cli.main(
        ["scan", str(FIXTURES / "vulnerable"), "--fail-on", politica, "--format", "json", "--output", str(tmp_path)]
    )

    capsys.readouterr()
    reporte = json.loads((tmp_path / "analisis.json").read_text(encoding="utf-8"))
    assert salida == codigo
    assert reporte["resultado_general"] == resultado
    assert reporte["total_hallazgos"] > 0
    assert reporte["hallazgos_bloqueantes"] == (reporte["total_hallazgos"] if codigo else 0)


@pytest.fixture
def modelo_falso(tmp_path):
    """Archivo con su huella registrada; las pruebas lo alteran después."""
    ruta = tmp_path / "modelo.joblib"
    ruta.write_bytes(b"contenido original")
    huella = hashlib.sha256(b"contenido original").hexdigest()
    ruta.with_name("modelo.joblib.sha256").write_text(f"{huella}  modelo.joblib\n", encoding="utf-8")
    return ruta


def escanear_con_modelo(modelo, salida):
    return ejecutar_vulnminer("scan", str(FIXTURES / "limpio"), "--modelo", str(modelo), "--output", str(salida), "-q")


def test_modelo_alterado_termina_con_2_y_reporte_error(modelo_falso, tmp_path):
    modelo_falso.write_bytes(b"contenido alterado")

    proceso = escanear_con_modelo(modelo_falso, tmp_path / "reporte")

    reporte = json.loads((tmp_path / "reporte" / "analisis.json").read_text(encoding="utf-8"))
    assert proceso.returncode == 2
    assert "modelo alterado" in proceso.stderr
    assert reporte["resultado_general"] == "ERROR"


@pytest.mark.parametrize(
    ("alterar", "mensaje"),
    [
        (lambda m: m.with_name("modelo.joblib.sha256").unlink(), "no tiene huella registrada"),
        (lambda m: m.with_name("modelo.joblib.sha256").write_text("no-es-un-sha256\n"), "no es un SHA256 válido"),
    ],
    ids=["sin-huella", "huella-invalida"],
)
def test_modelo_sin_huella_valida_termina_con_2(modelo_falso, tmp_path, alterar, mensaje):
    alterar(modelo_falso)

    proceso = escanear_con_modelo(modelo_falso, tmp_path / "reporte")

    assert proceso.returncode == 2
    assert mensaje in proceso.stderr


def test_un_modelo_alterado_nunca_se_deserializa(modelo_falso, monkeypatch):
    modelo_falso.write_bytes(b"contenido alterado")

    def no_deberia_cargarse(_ruta):
        raise AssertionError("se intentó deserializar un modelo sin verificar")

    monkeypatch.setattr(ModeloVulnminer, "cargar", staticmethod(no_deberia_cargarse))

    with pytest.raises(analizador.ErrorVulnminer, match="modelo alterado"):
        analizador.cargar_modelo(modelo_falso)


def test_acepta_una_huella_guardada_con_bom_desde_windows(modelo_falso):
    archivo_huella = modelo_falso.with_name("modelo.joblib.sha256")
    archivo_huella.write_text(archivo_huella.read_text(encoding="utf-8"), encoding="utf-8-sig")

    assert analizador.leer_modelo_verificado(modelo_falso) == b"contenido original"


def test_guardar_un_modelo_registra_su_huella(tmp_path):
    ruta = tmp_path / "reentrenado.joblib"

    ModeloVulnminer.guardar({"modelo": "de prueba"}, ruta)

    assert analizador.leer_modelo_verificado(ruta) == ruta.read_bytes()


def test_la_consola_muestra_el_resultado_y_la_politica(escaneo):
    proceso, _ = escaneo("vulnerable")

    assert "Resultado: RECHAZADO (política cualquiera: 2 hallazgo(s) bloqueante(s))" in proceso.stdout


def test_el_modelo_del_repositorio_pasa_la_verificacion():
    datos = analizador.leer_modelo_verificado(analizador.RUTA_MODELO)

    assert datos == analizador.RUTA_MODELO.read_bytes()
