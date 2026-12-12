#!/usr/bin/env python3
"""Validación final de seguridad antes de integrar en main (sección 5.6 y Figura 7 del enunciado).

Cada verificación devuelve (control, aprobado, detalle). El script publica la tabla en Markdown para el Job Summary
y termina en 1 si alguna falla, de modo que el merge hacia main queda bloqueado.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from resumen_analisis import cargar_reporte, celda, objeto, tabla, una_linea
from validar_ramas import leer_ramas

Verificacion = tuple[str, bool, str]
# Jobs de pruebas de pipeline.yml que deben terminar bien antes de integrar en main (Tabla 2, columna MAIN).
JOBS_DE_PRUEBAS = ("build-pruebas", "e2e", "pruebas-herramientas")
RAMAS_PROTEGIDAS = ("dev", "test", "main")
CHECKS_OBLIGATORIOS = ("validar-ramas", "control-seguridad")


def commit_del_pr(evento: Path) -> str | None:
    """Último commit del PR según el evento, o None si no se puede leer."""
    cabeza = objeto(objeto(objeto(cargar_reporte(evento)).get("pull_request")).get("head"))
    return cabeza.get("sha") if isinstance(cabeza.get("sha"), str) else None


def verificar_procedencia(evento: Path, punta_test: str) -> Verificacion:
    """Hacia main solo se integra test (5.6, paso 1), del mismo repositorio y en su último commit."""
    control = "Procedencia (validación de origen)"
    cabeza = commit_del_pr(evento)
    try:
        origen, destino, mismo_repositorio = leer_ramas(evento)
    except (OSError, KeyError, TypeError, ValueError):
        cabeza = None
    if cabeza is None:
        return control, False, "el evento del PR no tiene ramas, repositorios y commit válidos"
    if (origen, destino, mismo_repositorio) != ("test", "main", True):
        return control, False, f"{origen} → {destino}: hacia main solo se integra test del mismo repositorio"
    if cabeza != punta_test:
        return control, False, "el PR no apunta al último commit de test; vuelve a ejecutar el pipeline"
    return control, True, f"test → main en el commit {cabeza[:7]}, el último de test"


def verificar_modelo(modelo: Path, huella: Path) -> Verificacion:
    """Verificación de artefactos (Figura 7): el modelo del PR es idéntico al que registra la huella de confianza."""
    control = "Integridad del modelo"
    try:
        esperada = huella.read_text(encoding="utf-8").split()[0].lower()
        real = hashlib.sha256(modelo.read_bytes()).hexdigest()
    except (OSError, IndexError, UnicodeDecodeError):
        return control, False, "no se encontró el modelo o su huella de confianza"
    if real != esperada:
        return control, False, "la huella SHA256 del modelo no coincide con la de confianza"
    return control, True, f"SHA256 {real[:12]}… igual a la huella de confianza"


def verificar_pruebas(resultados: dict) -> Verificacion:
    """Resultado de las pruebas automatizadas (5.6, paso 3): todas las de la columna MAIN de la Tabla 2."""
    control = "Pruebas automatizadas"
    fallidas = [job for job in JOBS_DE_PRUEBAS if objeto(resultados.get(job)).get("result") != "success"]
    if fallidas:
        return control, False, "sin éxito: " + ", ".join(fallidas)
    return control, True, "unitarias, integración, API, autenticación, e2e y herramientas superadas"


def verificar_reporte(reporte: dict | None, commit: str | None) -> Verificacion:
    """Control final de seguridad (5.6, paso 2): vulnminer aprobó el proyecto completo de este mismo commit."""
    control = "Análisis de seguridad del proyecto completo"
    if reporte is None:
        return control, False, "no se encontró el reporte del análisis"
    problemas = []
    if reporte.get("resultado_general") != "APROBADO":
        problemas.append(f"resultado {reporte.get('resultado_general')}")
    if reporte.get("alcance") != "proyecto completo":
        problemas.append(f"alcance «{reporte.get('alcance')}» en lugar del proyecto completo")
    if reporte.get("politica") != "cualquiera":
        problemas.append(f"política «{reporte.get('politica')}» más permisiva que «cualquiera»")
    if not commit or reporte.get("commit") != commit:
        problemas.append("el reporte corresponde a otro commit")
    if problemas:
        return control, False, "; ".join(problemas)
    archivos = objeto(reporte.get("resumen")).get("archivos_analizados")
    return control, True, f"APROBADO sin hallazgos en {archivos} archivos (política «cualquiera»)"


def incumplimientos(reglas: object) -> list[str]:
    """Políticas de la sección 4.2 que faltan en las reglas activas de una rama (API rules/branches)."""
    reglas = [objeto(r) for r in reglas] if isinstance(reglas, list) else []

    def parametros(tipo: str) -> list[dict]:
        return [objeto(r.get("parameters")) for r in reglas if r.get("type") == tipo]

    faltan = []
    if not any(r.get("type") == "deletion" for r in reglas):
        faltan.append("bloqueo del borrado")
    if not any(r.get("type") == "non_fast_forward" for r in reglas):
        faltan.append("bloqueo del force push")
    revisiones = parametros("pull_request")
    aprobaciones = [p.get("required_approving_review_count") for p in revisiones]
    if not any(isinstance(n, int) and n >= 1 for n in aprobaciones):
        faltan.append("PR con al menos una aprobación")
    if not any(p.get("require_code_owner_review") is True for p in revisiones):
        faltan.append("revisión de CODEOWNERS")
    checks = [c for p in parametros("required_status_checks") for c in p.get("required_status_checks") or []]
    contextos = {objeto(c).get("context") for c in checks}
    faltan += [f"check obligatorio {check}" for check in CHECKS_OBLIGATORIOS if check not in contextos]
    return faltan


def verificar_politicas(carpeta: Path) -> Verificacion:
    """Cumplimiento de las políticas de protección de ramas (5.6, paso 4) en dev, test y main."""
    control = "Políticas de protección de ramas"
    problemas = []
    for rama in RAMAS_PROTEGIDAS:
        try:
            reglas = json.loads((carpeta / f"reglas-{rama}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            problemas.append(f"{rama}: no se pudieron consultar sus reglas")
            continue
        if faltan := incumplimientos(reglas):
            problemas.append(f"{rama}: falta {', '.join(faltan)}")
    if problemas:
        return control, False, "; ".join(problemas)
    return (
        control,
        True,
        "dev, test y main: solo PR con aprobación y CODEOWNERS, checks obligatorios, sin borrado ni force push",
    )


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
    parser.add_argument("--modelo", type=Path, required=True, help="modelo del PR (vulnminer.joblib)")
    parser.add_argument("--huella", type=Path, required=True, help="huella SHA256 de confianza del modelo")
    parser.add_argument("--reporte", type=Path, required=True, help="analisis.json del análisis completo")
    parser.add_argument("--pruebas", default="{}", help="resultado de los jobs de pruebas: toJSON(needs)")
    parser.add_argument("--reglas", type=Path, required=True, help="carpeta con reglas-<rama>.json de la API")
    args = parser.parse_args()
    try:
        resultados = objeto(json.loads(args.pruebas))
    except ValueError:
        resultados = {}

    verificaciones = [
        verificar_procedencia(args.evento, args.punta_test),
        verificar_pruebas(resultados),
        verificar_reporte(cargar_reporte(args.reporte), commit_del_pr(args.evento)),
        verificar_modelo(args.modelo, args.huella),
        verificar_politicas(args.reglas),
    ]
    sys.stdout.write(resumen(verificaciones))
    fallidas = [(control, detalle) for control, ok, detalle in verificaciones if not ok]
    for control, detalle in fallidas:
        print(f"::error::{control}: {una_linea(detalle)}", file=sys.stderr)
    return 1 if fallidas else 0


if __name__ == "__main__":
    raise SystemExit(main())
