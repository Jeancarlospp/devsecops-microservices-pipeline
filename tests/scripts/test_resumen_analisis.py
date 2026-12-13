"""Comprueba el resumen del análisis que se publica en el Job Summary de GitHub Actions."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "resumen_analisis.py"
FRAGMENTO_DE_CODIGO = 'db.query("SELECT * FROM productos WHERE nombre = " + req.query.q)'


def hallazgo(numero: int, archivo: str = "src/buscar.js") -> dict:
    return {
        "id": f"VM-{numero:03d}",
        "microservicio": "pedidos",
        "archivo": archivo,
        "linea": 7,
        "categoria": {"codigo": "A05:2025", "nombre": "Inyección", "probabilidad": 0.99},
        "severidad": "Crítica",
        "confianza": 0.97,
        "descripcion": "Consulta SQL construida por concatenación.",
        "evidencia": {"fragmento": [{"linea": 7, "codigo": FRAGMENTO_DE_CODIGO, "resaltada": True}]},
        "recomendacion": "Usar consultas parametrizadas.",
        "bloqueante": True,
    }


def reporte(resultado: str = "APROBADO", hallazgos: list[dict] | None = None, **extra) -> dict:
    hallazgos = hallazgos or []
    return {
        "commit": "57860deebc35143262ac9ac68e37866475a44a1d",
        "pull_request": 18,
        "rama_origen": "feature/demo",
        "rama_destino": "dev",
        "resultado_general": resultado,
        "politica": "cualquiera",
        "alcance": "cambios respecto a origin/dev",
        "total_hallazgos": len(hallazgos),
        "hallazgos_bloqueantes": sum(h["bloqueante"] for h in hallazgos),
        "resumen": {"archivos_analizados": 3, "por_severidad": {"Crítica": len(hallazgos), "Alta": 0}},
        "hallazgos": hallazgos,
        **extra,
    }


def ejecutar(tmp_path: Path, contenido: str | None, codigo: str) -> str:
    ruta = tmp_path / "analisis.json"
    if contenido is not None:
        ruta.write_text(contenido, encoding="utf-8")
    proceso = subprocess.run(
        [sys.executable, str(SCRIPT), str(ruta), "--codigo", codigo],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=10,
        check=False,
    )
    assert proceso.returncode == 0, proceso.stderr
    return proceso.stdout


def test_aprobado_sin_hallazgos_muestra_la_decision_y_el_contexto(tmp_path):
    salida = ejecutar(tmp_path, json.dumps(reporte()), "0")

    assert "✅ APROBADO" in salida
    assert "| Código de salida | 0 |" in salida
    assert "57860deebc35143262ac9ac68e37866475a44a1d" in salida
    assert "feature/demo → dev" in salida
    assert "| 0 | 0 | 0 | 0 |" in salida
    assert "### Hallazgos\n" not in salida


def test_rechazado_lista_los_hallazgos_sin_fragmentos_de_codigo(tmp_path):
    salida = ejecutar(tmp_path, json.dumps(reporte("RECHAZADO", [hallazgo(1)])), "1")

    assert "❌ RECHAZADO" in salida
    assert "| VM-001 | Crítica | A05:2025 Inyección | pedidos | src/buscar.js:7 | 97% | sí |" in salida
    assert "SELECT" not in salida
    assert "parametrizadas" not in salida


def test_error_muestra_el_motivo(tmp_path):
    datos = reporte("ERROR", error="modelo alterado: la huella SHA256 no coincide")
    salida = ejecutar(tmp_path, json.dumps(datos), "2")

    assert "⚠️ ERROR" in salida
    assert "| Motivo del error | modelo alterado: la huella SHA256 no coincide |" in salida


@pytest.mark.parametrize("contenido", [None, "{no es json", "[1, 2]"])
def test_sin_reporte_valido_informa_el_bloqueo(tmp_path, contenido):
    salida = ejecutar(tmp_path, contenido, "2")

    assert "no generó un reporte válido (código de salida 2)" in salida
    assert "El merge queda bloqueado." in salida


def test_escapa_lo_que_controla_el_autor_del_pr(tmp_path):
    datos = reporte("RECHAZADO", [hallazgo(1, archivo="src/a|b`<img src=x>.js")], rama_origen="feature/x|y")
    salida = ejecutar(tmp_path, json.dumps(datos), "1")

    assert r"src/a\|b\`&lt;img src=x&gt;.js:7" in salida
    assert r"feature/x\|y → dev" in salida
    assert "<img" not in salida


def test_una_barra_invertida_no_rompe_la_celda_ni_crea_enlaces(tmp_path):
    datos = reporte("RECHAZADO", [hallazgo(1, archivo="a\\|[aprobado](https://x).js")])
    salida = ejecutar(tmp_path, json.dumps(datos), "1")

    assert r"a\\\|\[aprobado\](https://x).js:7" in salida
    assert "[aprobado](" not in salida


def test_tolera_un_reporte_con_tipos_inesperados(tmp_path):
    datos = {**reporte("RECHAZADO"), "resultado_general": ["x"], "resumen": [1], "hallazgos": 5}
    salida = ejecutar(tmp_path, json.dumps(datos), "1")

    assert r"| Resultado | \['x'\] |" in salida
    assert "### Hallazgos\n" not in salida


def test_una_confianza_que_no_es_numero_se_muestra_vacia(tmp_path):
    datos = reporte("RECHAZADO", [{**hallazgo(1), "confianza": True}])
    salida = ejecutar(tmp_path, json.dumps(datos), "1")

    assert "| src/buscar.js:7 | — | sí |" in salida


def test_limita_la_tabla_y_avisa_cuantos_hallazgos_faltan(tmp_path):
    datos = reporte("RECHAZADO", [hallazgo(n) for n in range(1, 24)])
    salida = ejecutar(tmp_path, json.dumps(datos), "1")

    assert "| VM-020 |" in salida
    assert "| VM-021 |" not in salida
    assert "… y 3 hallazgos más en el reporte." in salida
