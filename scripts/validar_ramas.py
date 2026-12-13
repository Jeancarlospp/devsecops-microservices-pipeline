#!/usr/bin/env python3
"""Valida la promoción solicitada en un evento pull_request de GitHub Actions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PREFIJO_FEATURE = "feature/"
ORIGEN_POR_DESTINO = {"test": "dev", "main": "test"}


def permite_integracion(origen: str, destino: str, mismo_repositorio: bool) -> bool:
    if destino == "dev":
        return origen.startswith(PREFIJO_FEATURE) and origen != PREFIJO_FEATURE
    # Las promociones deben partir de la rama protegida del mismo repositorio.
    return mismo_repositorio and ORIGEN_POR_DESTINO.get(destino) == origen


def leer_ramas(ruta: Path) -> tuple[str, str, bool]:
    solicitud = json.loads(ruta.read_text(encoding="utf-8"))["pull_request"]
    origen, destino = solicitud["head"], solicitud["base"]
    rama_origen, rama_destino = origen["ref"], destino["ref"]
    repo_origen, repo_destino = origen["repo"]["id"], destino["repo"]["id"]

    if not all(isinstance(rama, str) and rama for rama in (rama_origen, rama_destino)):
        raise ValueError("Se requieren los nombres de ambas ramas")
    if not all(type(repo) is int and repo > 0 for repo in (repo_origen, repo_destino)):
        raise ValueError("Se requieren los identificadores de ambos repositorios")
    return rama_origen, rama_destino, repo_origen == repo_destino


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evento", type=Path, help="archivo JSON de GITHUB_EVENT_PATH")
    args = parser.parse_args()

    try:
        origen, destino, mismo_repositorio = leer_ramas(args.evento)
    except (OSError, KeyError, TypeError, ValueError):
        print(
            "Integración bloqueada. El evento pull_request no contiene ramas y repositorios válidos.", file=sys.stderr
        )
        return 1

    if not permite_integracion(origen, destino, mismo_repositorio):
        print(
            f"Integración bloqueada de {origen!r} a {destino!r}. "
            "El flujo permitido es feature/* -> dev -> test -> main. "
            "Las promociones a test y main deben salir del mismo repositorio.",
            file=sys.stderr,
        )
        return 1

    print(f"Integración permitida de {origen!r} a {destino!r}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
