"""Utilidades compartidas por las pruebas del motor vulnminer."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA_SECURITY = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"

# Permite importar el paquete en las pruebas que llaman a la CLI dentro del mismo proceso.
sys.path.insert(0, str(CARPETA_SECURITY))


def ejecutar_vulnminer(*argumentos: str) -> subprocess.CompletedProcess:
    """Ejecuta ``python -m vulnminer`` como lo hará el pipeline."""
    return subprocess.run(
        [sys.executable, "-m", "vulnminer", *argumentos],
        cwd=CARPETA_SECURITY,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
    )


@pytest.fixture
def escanear(tmp_path):
    """Escanea un fixture y devuelve (proceso, reporte JSON)."""

    def _escanear(nombre_fixture: str):
        proceso = ejecutar_vulnminer(
            "scan", str(FIXTURES / nombre_fixture), "--format", "json", "--output", str(tmp_path), "-q"
        )
        reporte = tmp_path / "analisis.json"
        datos = json.loads(reporte.read_text(encoding="utf-8")) if reporte.exists() else None
        return proceso, datos

    return _escanear
