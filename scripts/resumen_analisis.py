#!/usr/bin/env python3
"""Escribe en Markdown el resumen del reporte de vulnminer para el Job Summary de GitHub Actions.

No incluye fragmentos de código: solo la ubicación, la clasificación y la decisión de cada hallazgo.
El reporte completo queda en el artefacto del run.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import sys
from pathlib import Path

MAXIMO_HALLAZGOS = 20
SEVERIDADES = ("Crítica", "Alta", "Media", "Baja")
ESTADOS = {"APROBADO": "✅ APROBADO", "RECHAZADO": "❌ RECHAZADO", "ERROR": "⚠️ ERROR"}
# Caracteres con significado en Markdown; la barra invertida va primero para no escapar dos veces.
MARKDOWN = ("\\", "|", "`", "*", "_", "[", "]")


def cargar_reporte(ruta: Path) -> dict | None:
    """El reporte como diccionario, o None si falta o no es un JSON con un objeto."""
    try:
        reporte = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return reporte if isinstance(reporte, dict) else None


def una_linea(valor: object) -> str:
    """Texto en una sola línea: un salto de línea podría romper la tabla o inyectar comandos de GitHub Actions."""
    return " ".join(str(valor).split())


def celda(valor: object) -> str:
    """Texto seguro dentro de una tabla Markdown: los nombres de rama y de archivo los controla el autor del PR."""
    if valor is None or valor == "":
        return "—"
    texto = html.escape(una_linea(valor), quote=False)
    for caracter in MARKDOWN:
        texto = texto.replace(caracter, "\\" + caracter)
    return texto


def objeto(valor: object) -> dict:
    """El valor si es un diccionario; si no, uno vacío (el reporte puede venir incompleto o mal formado)."""
    return valor if isinstance(valor, dict) else {}


def hallazgos_del_reporte(reporte: dict) -> list[dict]:
    """Los hallazgos bien formados del reporte (descarta los que no son objetos)."""
    lista = reporte.get("hallazgos")
    return [h for h in lista if isinstance(h, dict)] if isinstance(lista, list) else []


def tabla(encabezados: list[str], filas: list[list[str]]) -> list[str]:
    return [
        "| " + " | ".join(encabezados) + " |",
        "|" + "---|" * len(encabezados),
        *("| " + " | ".join(fila) + " |" for fila in filas),
    ]


def datos_generales(reporte: dict, resumen: dict, codigo: str) -> list[list[str]]:
    resultado = reporte.get("resultado_general")
    filas = [
        ["Resultado", ESTADOS.get(resultado, celda(resultado)) if isinstance(resultado, str) else celda(resultado)],
        ["Código de salida", celda(codigo)],
        ["Política (`--fail-on`)", celda(reporte.get("politica"))],
        ["Commit", celda(reporte.get("commit"))],
        ["Pull Request", celda(reporte.get("pull_request"))],
        ["Ramas", f"{celda(reporte.get('rama_origen'))} → {celda(reporte.get('rama_destino'))}"],
        ["Alcance", celda(reporte.get("alcance"))],
        ["Archivos analizados", celda(resumen.get("archivos_analizados"))],
        [
            "Hallazgos (bloqueantes)",
            f"{celda(reporte.get('total_hallazgos'))} ({celda(reporte.get('hallazgos_bloqueantes'))})",
        ],
    ]
    if reporte.get("error"):
        filas.append(["Motivo del error", celda(reporte["error"])])
    return filas


def fila_hallazgo(hallazgo: dict) -> list[str]:
    categoria = objeto(hallazgo.get("categoria"))
    confianza = hallazgo.get("confianza")
    es_numero = isinstance(confianza, int | float) and not isinstance(confianza, bool) and math.isfinite(confianza)
    return [
        celda(hallazgo.get("id")),
        celda(hallazgo.get("severidad")),
        celda(f"{categoria.get('codigo', '')} {categoria.get('nombre', '')}".strip()),
        celda(hallazgo.get("microservicio")),
        celda(f"{hallazgo.get('archivo', '')}:{hallazgo.get('linea', '')}"),
        f"{confianza:.0%}" if es_numero else "—",
        "sí" if hallazgo.get("bloqueante") else "no",
    ]


def generar_resumen(reporte: dict | None, codigo: str) -> str:
    lineas = ["## Análisis de seguridad con vulnminer", ""]
    if reporte is None:
        lineas.append(
            f"⚠️ **ERROR**: el análisis no generó un reporte válido (código de salida {celda(codigo)}). "
            "El merge queda bloqueado."
        )
        return "\n".join(lineas) + "\n"

    resumen = objeto(reporte.get("resumen"))
    lineas += tabla(["Dato", "Valor"], datos_generales(reporte, resumen, codigo))
    por_severidad = objeto(resumen.get("por_severidad"))
    lineas += ["", "### Hallazgos por severidad", ""]
    lineas += tabla(list(SEVERIDADES), [[celda(por_severidad.get(s, 0)) for s in SEVERIDADES]])

    hallazgos = hallazgos_del_reporte(reporte)
    if hallazgos:
        lineas += ["", "### Hallazgos", ""]
        encabezados = ["ID", "Severidad", "Categoría", "Microservicio", "Archivo:línea", "Confianza", "Bloquea"]
        lineas += tabla(encabezados, [fila_hallazgo(h) for h in hallazgos[:MAXIMO_HALLAZGOS]])
        if len(hallazgos) > MAXIMO_HALLAZGOS:
            lineas += ["", f"… y {len(hallazgos) - MAXIMO_HALLAZGOS} hallazgos más en el reporte."]
    lineas += ["", "El reporte completo (JSON y HTML) está en los artefactos de este run."]
    return "\n".join(lineas) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reporte", type=Path, help="ruta de analisis.json")
    parser.add_argument("--codigo", default="", help="código de salida de vulnminer")
    args = parser.parse_args()
    sys.stdout.write(generar_resumen(cargar_reporte(args.reporte), args.codigo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
