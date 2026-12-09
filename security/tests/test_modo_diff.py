"""Modo diff (``scan --base``) sobre un repositorio git temporal con un microservicio."""

import json
import subprocess

import pytest
from conftest import FIXTURES, ejecutar_vulnminer

CODIGO_VULNERABLE = (FIXTURES / "vulnerable" / "servicio-demo" / "buscar.js").read_text(encoding="utf-8")
CODIGO_LIMPIO = (FIXTURES / "limpio" / "servicio-demo" / "calculos.py").read_text(encoding="utf-8")


class Repositorio:
    def __init__(self, ruta):
        self.ruta = ruta
        self.ruta.mkdir()
        self.git("init", "-q", "-b", "base")

    def git(self, *argumentos):
        subprocess.run(
            ["git", "-c", "user.name=Pruebas", "-c", "user.email=pruebas@example.com", "-c", "commit.gpgsign=false"]
            + list(argumentos),
            cwd=self.ruta,
            check=True,
            capture_output=True,
        )

    def commit(self, archivos: dict[str, str], mensaje: str):
        for nombre, contenido in archivos.items():
            ruta = self.ruta / nombre
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(contenido, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", mensaje)

    def escanear(self, base, salida):
        proceso = ejecutar_vulnminer(
            "scan", str(self.ruta / "services"), "--base", base, "--format", "json", "--output", str(salida), "-q"
        )
        reporte = salida / "analisis.json"
        return proceso, json.loads(reporte.read_text(encoding="utf-8")) if reporte.exists() else None


@pytest.fixture
def repo(tmp_path):
    """Rama ``base`` con un archivo vulnerable ya integrado y rama ``feature`` creada desde ella."""
    repositorio = Repositorio(tmp_path / "repo")
    repositorio.commit(
        {
            "services/pedidos/package.json": '{"name": "pedidos", "dependencies": {"express": "^4"}}\n',
            "services/pedidos/src/legado.js": CODIGO_VULNERABLE,
        },
        "estado inicial",
    )
    repositorio.git("switch", "-q", "-c", "feature")
    return repositorio


def test_solo_analiza_los_archivos_modificados(repo, tmp_path):
    repo.commit({"services/pedidos/src/calculos.py": CODIGO_LIMPIO}, "cambio limpio")

    proceso, reporte = repo.escanear("base", tmp_path / "reporte")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["alcance"] == "archivos modificados"
    assert reporte["resumen"]["archivos_analizados"] == 1
    assert reporte["hallazgos"] == []


def test_hallazgo_en_archivo_modificado_conserva_el_microservicio(repo, tmp_path):
    repo.commit({"services/pedidos/src/buscar.js": CODIGO_VULNERABLE}, "cambio vulnerable")

    proceso, reporte = repo.escanear("base", tmp_path / "reporte")

    assert proceso.returncode == 1, proceso.stderr
    assert {h["archivo"] for h in reporte["hallazgos"]} == {"pedidos/src/buscar.js"}
    assert {h["microservicio"] for h in reporte["hallazgos"]} == {"pedidos"}


def test_ignora_lo_que_avanzo_la_rama_base_despues_de_crear_la_feature(repo, tmp_path):
    repo.commit({"services/pedidos/src/calculos.py": CODIGO_LIMPIO}, "cambio limpio")
    repo.git("switch", "-q", "base")
    repo.commit(
        {"services/pedidos/src/legado.js": CODIGO_VULNERABLE + "// ajuste\n"}, "otro integrante integra en base"
    )
    repo.git("switch", "-q", "feature")

    proceso, reporte = repo.escanear("base", tmp_path / "reporte")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["resumen"]["archivos_analizados"] == 1


def test_sin_cambios_analizables_termina_con_0_y_lo_indica(repo, tmp_path):
    repo.commit({"services/pedidos/README.md": "# Pedidos\n"}, "solo documentación")

    proceso, reporte = repo.escanear("base", tmp_path / "reporte")

    assert proceso.returncode == 0, proceso.stderr
    assert reporte["resumen"]["archivos_analizados"] == 0
    assert "sin cambios analizables" in proceso.stdout


def test_referencia_base_inexistente_termina_con_2(repo, tmp_path):
    proceso, reporte = repo.escanear("no-existe", tmp_path / "reporte")

    assert proceso.returncode == 2
    assert "no existe en el repositorio" in proceso.stderr
    assert reporte["resultado_general"] == "ERROR"
