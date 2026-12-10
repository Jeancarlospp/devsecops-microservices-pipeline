"""Códigos de salida de ``vulnminer scan`` (Tabla 1 del enunciado): 0 exitoso, 1 vulnerabilidades, 2 error."""

import hashlib

import pytest
from conftest import FIXTURES, ejecutar_vulnminer
from vulnminer import analizador, cli

EXITO, VULNERABILIDADES, ERROR_EJECUCION = 0, 1, 2


def assert_error_controlado(codigo: int, stderr: str) -> None:
    assert codigo == ERROR_EJECUCION
    assert stderr.startswith("error de ejecución:")
    assert "Traceback" not in stderr


def test_proyecto_sin_hallazgos_termina_con_0(escanear):
    proceso, reporte = escanear("limpio")

    assert proceso.returncode == EXITO, proceso.stderr
    assert reporte["resumen"]["hallazgos"] == 0


def test_proyecto_con_hallazgos_termina_con_1(escanear):
    proceso, reporte = escanear("vulnerable")

    assert proceso.returncode == VULNERABILIDADES, proceso.stderr
    assert reporte["resumen"]["hallazgos"] > 0


@pytest.fixture
def modelo_danado(tmp_path):
    """Archivo con huella válida que no es un modelo: llega hasta la carga y falla ahí."""
    ruta = tmp_path / "danado.joblib"
    contenido = b"esto no es un modelo serializado"
    ruta.write_bytes(contenido)
    ruta.with_name("danado.joblib.sha256").write_text(f"{hashlib.sha256(contenido).hexdigest()}  danado.joblib\n")
    return ruta


@pytest.mark.parametrize(
    ("argumentos", "mensaje"),
    [
        (["scan", "no-existe"], "no es un directorio"),
        (["scan", str(FIXTURES / "limpio"), "--modelo", "no-existe.joblib"], "no se encontró el modelo"),
        (["scan", str(FIXTURES / "limpio"), "--format", "xml"], "formato no válido"),
    ],
    ids=["ruta-inexistente", "modelo-ausente", "argumento-invalido"],
)
def test_entrada_invalida_termina_con_2(tmp_path, argumentos, mensaje):
    proceso = ejecutar_vulnminer(*argumentos, "--output", str(tmp_path), "-q")

    assert_error_controlado(proceso.returncode, proceso.stderr)
    assert mensaje in proceso.stderr


def test_modelo_danado_termina_con_2(tmp_path, modelo_danado):
    proceso = ejecutar_vulnminer(
        "scan", str(FIXTURES / "limpio"), "--modelo", str(modelo_danado), "--output", str(tmp_path), "-q"
    )

    assert_error_controlado(proceso.returncode, proceso.stderr)
    assert "dañado o no es compatible" in proceso.stderr


def test_excepcion_interna_termina_con_2_sin_traceback(tmp_path, monkeypatch, capsys):
    def falla(*_args, **_kwargs):
        raise RuntimeError("fallo simulado")

    monkeypatch.setattr(analizador, "analizar_proyecto", falla)

    codigo = cli.main(["scan", str(FIXTURES / "limpio"), "--output", str(tmp_path), "-q"])

    stderr = capsys.readouterr().err
    assert_error_controlado(codigo, stderr)
    assert "RuntimeError: fallo simulado" in stderr
