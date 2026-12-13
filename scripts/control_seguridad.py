#!/usr/bin/env python3
"""Decide si un PR superó todos los controles obligatorios de la Tabla 2 del enunciado.

Es el check que exige el ruleset (políticas 3 y 7 de la sección 4.2): recibe el resultado de cada job del pipeline
(``toJSON(needs)``) y termina en 1 si alguno falló, se canceló o no se ejecutó. Así un control que no pudo
ejecutarse bloquea el merge (actividad 13 de la sección 4.4) en lugar de contar como aprobado.
"""

from __future__ import annotations

import argparse
import json
import sys

from resumen_analisis import objeto, tabla

# Jobs de pipeline.yml que componen el control de seguridad, con el control de la Tabla 2 que cubren.
CONTROLES = {
    "validar-ramas": "Validación de ramas",
    "build-pruebas": "Compilación, pruebas unitarias y de integración (y de API y autenticación hacia test y main)",
    "pruebas-herramientas": "Pruebas del motor de análisis y de los scripts del pipeline",
    "analisis-vulnminer": "Modelo de minería de datos y generación de reportes",
    "e2e": "Pruebas funcionales y de integración entre microservicios",
    "validacion-final": "Validación final de seguridad",
}
# Ramas destino en que un control no corresponde según la Tabla 2 (su condición if: lo omite a propósito). En
# cualquier otro caso, un control omitido bloquea: por ejemplo, e2e omitido en un PR hacia main.
NO_APLICA = {"e2e": {"dev"}, "validacion-final": {"dev", "test"}}


def evaluar(resultados: dict, destino: str) -> list[tuple[str, str, bool]]:
    """Para cada control: (job, resultado, aprobado)."""
    evaluacion = []
    for job in CONTROLES:
        resultado = objeto(resultados.get(job)).get("result") or "no ejecutado"
        if resultado == "skipped" and destino in NO_APLICA.get(job, ()):
            evaluacion.append((job, f"no aplica hacia {destino}", True))
        else:
            evaluacion.append((job, str(resultado), resultado == "success"))
    return evaluacion


def resumen(evaluacion: list[tuple[str, str, bool]], destino: str) -> str:
    filas = [[f"`{job}`", CONTROLES[job], resultado, "✅" if ok else "❌"] for job, resultado, ok in evaluacion]
    aprobado = all(ok for *_, ok in evaluacion)
    veredicto = "✅ Todos los controles obligatorios se cumplieron." if aprobado else "❌ El merge queda bloqueado."
    lineas = [f"## Control de seguridad (PR hacia `{destino}`)", "", *tabla(["Job", "Control", "Resultado", ""], filas)]
    return "\n".join([*lineas, "", veredicto]) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", required=True, help="rama destino del PR")
    args = parser.parse_args()
    try:
        resultados = objeto(json.loads(sys.stdin.read()))
    except ValueError:
        resultados = {}
    evaluacion = evaluar(resultados, args.destino)
    sys.stdout.write(resumen(evaluacion, args.destino))
    fallidos = [job for job, _, ok in evaluacion if not ok]
    for job in fallidos:
        print(f"::error::El control obligatorio {job} no se cumplió: el merge queda bloqueado.", file=sys.stderr)
    return 1 if fallidos else 0


if __name__ == "__main__":
    raise SystemExit(main())
