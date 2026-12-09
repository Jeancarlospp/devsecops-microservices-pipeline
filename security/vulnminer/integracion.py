"""Datos de la solicitud de integración que acompañan al reporte (sección 4.3, requisito 7).

En GitHub Actions se leen del evento del Pull Request (``GITHUB_EVENT_PATH``): ``GITHUB_SHA`` apunta a un
commit de merge temporal, no al último commit del desarrollador. Fuera de Actions se consulta git.
"""

import json
import os
from pathlib import Path

from . import ErrorVulnminer
from .cambios import ejecutar_git


def _pull_request_del_evento() -> dict | None:
    ruta = os.environ.get("GITHUB_EVENT_PATH")
    if not ruta:
        return None
    try:
        evento = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    pull_request = evento.get("pull_request") if isinstance(evento, dict) else None
    return pull_request if isinstance(pull_request, dict) else None


def _git_o_nada(directorio: Path, *argumentos: str) -> str | None:
    try:
        return ejecutar_git(directorio, *argumentos).strip() or None
    except ErrorVulnminer:
        return None


def _objeto(valor) -> dict:
    return valor if isinstance(valor, dict) else {}


def _nombre_de_rama(directorio: Path, referencia: str | None) -> str | None:
    """``origin/dev`` o ``dev`` → ``dev``; un commit o ``HEAD~3`` no es una rama → ``None``."""
    if not referencia or referencia.startswith("-"):
        return None
    completa = _git_o_nada(directorio, "rev-parse", "--symbolic-full-name", referencia) or ""
    if completa.startswith("refs/heads/"):
        return completa.removeprefix("refs/heads/")
    if completa.startswith("refs/remotes/"):
        return completa.removeprefix("refs/remotes/").split("/", 1)[-1]
    return None


def datos_integracion(raiz: Path, base: str | None = None) -> dict:
    """Commit, Pull Request y ramas de la integración analizada (``None`` si no se pueden saber)."""
    pull_request = _pull_request_del_evento()
    if pull_request:
        cabeza, destino = _objeto(pull_request.get("head")), _objeto(pull_request.get("base"))
        return {
            "commit": cabeza.get("sha"),
            "pull_request": pull_request.get("number"),
            "rama_origen": cabeza.get("ref"),
            "rama_destino": destino.get("ref"),
        }
    if not raiz.is_dir():
        return {"commit": None, "pull_request": None, "rama_origen": None, "rama_destino": None}
    return {
        "commit": _git_o_nada(raiz, "rev-parse", "HEAD"),
        "pull_request": None,
        "rama_origen": _nombre_de_rama(raiz, "HEAD"),
        "rama_destino": _nombre_de_rama(raiz, base),
    }
