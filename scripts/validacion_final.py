#!/usr/bin/env python3
"""Validación final de seguridad antes de integrar en main (sección 5.6 y Figura 7 del enunciado).

Cada verificación devuelve (control, aprobado, detalle). El script publica la tabla en Markdown para el Job Summary
y termina en 1 si alguna falla, de modo que el merge hacia main queda bloqueado.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from resumen_analisis import celda, tabla, una_linea
from validar_ramas import leer_ramas

Verificacion = tuple[str, bool, str]


def verificar_procedencia(evento: Path, punta_test: str) -> Verificacion:
    """Hacia main solo se integra test (5.6, paso 1), del mismo repositorio y en su último commit."""
    control = "Procedencia (validación de origen)"
    try:
        origen, destino, mismo_repositorio = leer_ramas(evento)
        cabeza = json.loads(evento.read_text(encoding="utf-8"))["pull_request"]["head"]["sha"]
    except (OSError, KeyError, TypeError, ValueError):
        return control, False, "el evento del PR no tiene ramas, repositorios y commit válidos"
    if (origen, destino, mismo_repositorio) != ("test", "main", True):
        return control, False, f"{origen} → {destino}: hacia main solo se integra test del mismo repositorio"
    if cabeza != punta_test:
        return control, False, "el PR no apunta al último commit de test; vuelve a ejecutar el pipeline"
    return control, True, f"test → main en el commit {cabeza[:7]}, el último de test"


def resumen(verificaciones: list[Verificacion]) -> str:
    filas = [[celda(control), "✅" if ok else "❌", celda(detalle)] for control, ok, detalle in verificaciones]
    aprobado = all(ok for _, ok, _ in verificaciones)
    veredicto = "✅ Validación final superada." if aprobado else "❌ Validación final fallida: merge bloqueado."
    lineas = ["## Validación final hacia main", "", *tabla(["Control", "", "Detalle"], filas), "", veredicto]
    return "\n".join(lineas) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evento", type=Path, required=True, help="archivo JSON de GITHUB_EVENT_PATH")
    parser.add_argument("--punta-test", required=True, help="último commit de la rama test (git rev-parse)")
    args = parser.parse_args()

    verificaciones = [verificar_procedencia(args.evento, args.punta_test)]
    sys.stdout.write(resumen(verificaciones))
    fallidas = [(control, detalle) for control, ok, detalle in verificaciones if not ok]
    for control, detalle in fallidas:
        print(f"::error::{control}: {una_linea(detalle)}", file=sys.stderr)
    return 1 if fallidas else 0


if __name__ == "__main__":
    raise SystemExit(main())
