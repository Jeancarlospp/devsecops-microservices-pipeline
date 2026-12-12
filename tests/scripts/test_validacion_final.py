"""Comprueba la validación final hacia main (sección 5.6 del enunciado): procedencia, pruebas, análisis, modelo y
políticas de protección de ramas."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(CARPETA_SCRIPTS))

import validacion_final  # noqa: E402

COMMIT = "a8c42f1aa0000000000000000000000000000000"
REPOSITORIO = 123
PRUEBAS_OK = {job: {"result": "success"} for job in validacion_final.JOBS_DE_PRUEBAS}
REGLAS_COMPLETAS = [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {"required_approving_review_count": 1, "require_code_owner_review": True}},
    {
        "type": "required_status_checks",
        "parameters": {"required_status_checks": [{"context": "validar-ramas"}, {"context": "control-seguridad"}]},
    },
]


def escribir_evento(carpeta: Path, origen: str = "test", repo_origen: int = REPOSITORIO) -> Path:
    evento = carpeta / "evento.json"
    pull_request = {
        "head": {"ref": origen, "sha": COMMIT, "repo": {"id": repo_origen}},
        "base": {"ref": "main", "repo": {"id": REPOSITORIO}},
    }
    evento.write_text(json.dumps({"pull_request": pull_request}), encoding="utf-8")
    return evento


def reporte_aprobado(**cambios) -> dict:
    return {
        "commit": COMMIT,
        "resultado_general": "APROBADO",
        "alcance": "proyecto completo",
        "politica": "cualquiera",
        "resumen": {"archivos_analizados": 43},
        **cambios,
    }


def escribir_reglas(carpeta: Path, por_rama: dict[str, object] | None = None) -> Path:
    destino = carpeta / "reglas"
    destino.mkdir()
    for rama in validacion_final.RAMAS_PROTEGIDAS:
        reglas = (por_rama or {}).get(rama, REGLAS_COMPLETAS)
        (destino / f"reglas-{rama}.json").write_text(json.dumps(reglas), encoding="utf-8")
    return destino


@pytest.mark.parametrize(("origen", "repo_origen"), [("dev", REPOSITORIO), ("feature/x", REPOSITORIO), ("test", 999)])
def test_la_procedencia_solo_acepta_test_del_mismo_repositorio(tmp_path, origen, repo_origen):
    evento = escribir_evento(tmp_path, origen, repo_origen)

    _, aprobado, detalle = validacion_final.verificar_procedencia(evento, COMMIT, COMMIT)

    assert not aprobado
    assert "solo se integra test" in detalle


def test_la_procedencia_rechaza_un_destino_distinto_de_main(tmp_path):
    evento = escribir_evento(tmp_path, "dev")
    evento.write_text(evento.read_text(encoding="utf-8").replace('"main"', '"test"'), encoding="utf-8")

    assert not validacion_final.verificar_procedencia(evento, COMMIT, COMMIT)[1]


def test_la_procedencia_exige_el_ultimo_commit_de_test(tmp_path):
    evento = escribir_evento(tmp_path)

    assert validacion_final.commit_del_pr(evento) == COMMIT
    assert validacion_final.verificar_procedencia(evento, COMMIT, COMMIT)[1]
    assert not validacion_final.verificar_procedencia(evento, COMMIT, "otro-commit")[1]
    assert not validacion_final.verificar_procedencia(evento, None, COMMIT)[1]


@pytest.mark.parametrize("contenido", ["", "no es json", "{}", '{"pull_request": {"head": {}}}'])
def test_un_evento_invalido_no_pasa_la_procedencia(tmp_path, contenido):
    evento = tmp_path / "evento.json"
    evento.write_text(contenido, encoding="utf-8")

    assert validacion_final.commit_del_pr(evento) is None
    assert not validacion_final.verificar_procedencia(evento, COMMIT, COMMIT)[1]


@pytest.mark.parametrize("estado", ["failure", "skipped", "cancelled", None])
@pytest.mark.parametrize("job", validacion_final.JOBS_DE_PRUEBAS)
def test_cualquier_prueba_sin_exito_bloquea(job, estado):
    resultados = {**PRUEBAS_OK, job: {"result": estado}}
    if estado is None:
        del resultados[job]

    _, aprobado, detalle = validacion_final.verificar_pruebas(resultados)

    assert not aprobado
    assert job in detalle


def test_pruebas_superadas():
    assert validacion_final.verificar_pruebas(PRUEBAS_OK)[1]


@pytest.mark.parametrize(
    ("cambios", "motivo"),
    [
        ({"resultado_general": "RECHAZADO"}, "resultado RECHAZADO"),
        ({"resultado_general": "ERROR"}, "resultado ERROR"),
        ({"alcance": "archivos modificados"}, "en lugar del proyecto completo"),
        ({"politica": "critica"}, "más permisiva"),
        ({"commit": "otro"}, "otro commit"),
    ],
)
def test_el_analisis_debe_aprobar_el_proyecto_completo_de_este_commit(cambios, motivo):
    _, aprobado, detalle = validacion_final.verificar_reporte(reporte_aprobado(**cambios), COMMIT)

    assert not aprobado
    assert motivo in detalle


def test_sin_reporte_o_sin_commit_bloquea():
    assert not validacion_final.verificar_reporte(None, COMMIT)[1]
    assert not validacion_final.verificar_reporte(reporte_aprobado(), None)[1]


def test_analisis_aprobado():
    _, aprobado, detalle = validacion_final.verificar_reporte(reporte_aprobado(), COMMIT)

    assert aprobado
    assert "43 archivos" in detalle


def test_el_modelo_debe_coincidir_con_la_huella(tmp_path):
    modelo = tmp_path / "vulnminer.joblib"
    modelo.write_bytes(b"modelo de prueba")
    huella = tmp_path / "vulnminer.joblib.sha256"
    huella.write_text(f"{hashlib.sha256(b'modelo de prueba').hexdigest()}  vulnminer.joblib\n", encoding="utf-8")

    assert validacion_final.verificar_modelo(modelo, huella)[1]

    modelo.write_bytes(b"modelo alterado")
    _, aprobado, detalle = validacion_final.verificar_modelo(modelo, huella)
    assert not aprobado
    assert "no coincide" in detalle


@pytest.mark.parametrize("falta", ["modelo", "huella", "huella vacía"])
def test_sin_modelo_o_sin_huella_bloquea(tmp_path, falta):
    modelo = tmp_path / "vulnminer.joblib"
    huella = tmp_path / "vulnminer.joblib.sha256"
    if falta != "modelo":
        modelo.write_bytes(b"x")
    if falta == "huella vacía":
        huella.write_text("", encoding="utf-8")

    assert not validacion_final.verificar_modelo(modelo, huella)[1]


def sin_regla(tipo: str) -> list[dict]:
    return [r for r in REGLAS_COMPLETAS if r["type"] != tipo]


def con_parametros(tipo: str, **parametros) -> list[dict]:
    return [*sin_regla(tipo), {"type": tipo, "parameters": parametros}]


@pytest.mark.parametrize(
    ("reglas", "falta"),
    [
        (sin_regla("deletion"), "bloqueo del borrado"),
        (sin_regla("non_fast_forward"), "bloqueo del force push"),
        (sin_regla("pull_request"), "PR con al menos una aprobación"),
        (
            con_parametros("pull_request", required_approving_review_count=0, require_code_owner_review=True),
            "aprobación",
        ),
        (con_parametros("pull_request", required_approving_review_count=1), "revisión de CODEOWNERS"),
        (sin_regla("required_status_checks"), "check obligatorio validar-ramas"),
        (
            con_parametros("required_status_checks", required_status_checks=[{"context": "validar-ramas"}]),
            "check obligatorio control-seguridad",
        ),
        ([], "bloqueo del borrado"),
        ("no es una lista", "bloqueo del borrado"),
    ],
)
def test_detecta_cada_politica_que_falta(reglas, falta):
    assert falta in ", ".join(validacion_final.incumplimientos(reglas))


def test_reglas_completas_no_tienen_incumplimientos():
    assert validacion_final.incumplimientos(REGLAS_COMPLETAS) == []


def test_las_politicas_se_exigen_en_las_tres_ramas(tmp_path):
    carpeta = escribir_reglas(tmp_path, {"test": sin_regla("non_fast_forward")})

    _, aprobado, detalle = validacion_final.verificar_politicas(carpeta)

    assert not aprobado
    assert detalle == "test: falta bloqueo del force push"


def test_sin_reglas_de_una_rama_bloquea(tmp_path):
    carpeta = escribir_reglas(tmp_path)
    (carpeta / "reglas-main.json").unlink()

    _, aprobado, detalle = validacion_final.verificar_politicas(carpeta)

    assert not aprobado
    assert "main: no se pudieron consultar sus reglas" in detalle


def ejecutar(tmp_path: Path, reporte: dict, pruebas: dict = PRUEBAS_OK) -> subprocess.CompletedProcess[str]:
    modelo = tmp_path / "vulnminer.joblib"
    modelo.write_bytes(b"modelo")
    huella = tmp_path / "vulnminer.joblib.sha256"
    huella.write_text(hashlib.sha256(b"modelo").hexdigest(), encoding="utf-8")
    ruta_reporte = tmp_path / "analisis.json"
    ruta_reporte.write_text(json.dumps(reporte), encoding="utf-8")
    argumentos = {
        "--evento": escribir_evento(tmp_path),
        "--punta-test": COMMIT,
        "--modelo": modelo,
        "--huella": huella,
        "--reporte": ruta_reporte,
        "--pruebas": json.dumps(pruebas),
        "--reglas": escribir_reglas(tmp_path),
    }
    return subprocess.run(
        [
            sys.executable,
            str(CARPETA_SCRIPTS / "validacion_final.py"),
            *(str(x) for par in argumentos.items() for x in par),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=10,
        check=False,
    )


def test_todo_correcto_habilita_la_integracion(tmp_path):
    resultado = ejecutar(tmp_path, reporte_aprobado())

    assert resultado.returncode == 0, resultado.stderr
    assert "✅ Validación final superada." in resultado.stdout
    assert resultado.stdout.count("| ✅ |") == 5


def test_si_las_pruebas_fallaron_bloquea_aunque_el_job_se_ejecute(tmp_path):
    resultado = ejecutar(tmp_path, reporte_aprobado(), {**PRUEBAS_OK, "e2e": {"result": "failure"}})

    assert resultado.returncode == 1
    assert "::error::Pruebas automatizadas: sin éxito: e2e" in resultado.stderr


def test_una_verificacion_fallida_bloquea_y_se_registra(tmp_path):
    resultado = ejecutar(tmp_path, reporte_aprobado(resultado_general="RECHAZADO"))

    assert resultado.returncode == 1
    assert "::error::Análisis de seguridad del proyecto completo: resultado RECHAZADO" in resultado.stderr
    assert "merge bloqueado" in resultado.stdout
