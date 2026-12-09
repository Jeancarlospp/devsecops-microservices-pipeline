"""Archivos modificados en una solicitud de integración (sección 4.3, requisitos 1 y 2 del enunciado).

Compara la rama base con ``HEAD`` mediante ``git diff <base>...HEAD``: los tres puntos usan el ancestro
común, así que solo aparecen los cambios propios de la rama, aunque la base haya avanzado.
"""

import subprocess
from pathlib import Path

from . import ErrorVulnminer

# Añadidos, copiados, modificados y renombrados: los borrados ya no tienen código que analizar.
FILTRO_DIFF = "ACMR"


def ejecutar_git(directorio: Path, *argumentos: str) -> str:
    try:
        proceso = subprocess.run(
            ["git", *argumentos],
            cwd=directorio,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as e:
        raise ErrorVulnminer(f"no se pudo ejecutar git ({e})") from e
    if proceso.returncode != 0:
        raise ErrorVulnminer(f"git {argumentos[0]} falló: {proceso.stderr.strip() or proceso.returncode}")
    return proceso.stdout


def archivos_modificados(raiz: Path, base: str) -> set[str]:
    """Rutas relativas a ``raiz`` (con ``/``) de los archivos que cambiaron entre ``base`` y ``HEAD``.

    Los archivos fuera de ``raiz`` se descartan: el análisis se limita al proyecto indicado.
    """
    if not base or base.startswith("-"):
        raise ErrorVulnminer(f"referencia base no válida: {base!r}")
    try:
        repositorio = Path(ejecutar_git(raiz, "rev-parse", "--show-toplevel").strip()).resolve()
    except ErrorVulnminer as e:
        raise ErrorVulnminer(f"{raiz} no está dentro de un repositorio git") from e
    try:
        ejecutar_git(repositorio, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    except ErrorVulnminer as e:
        raise ErrorVulnminer(f"la referencia base {base!r} no existe en el repositorio") from e

    salida = ejecutar_git(repositorio, "diff", "--name-only", "-z", f"--diff-filter={FILTRO_DIFF}", f"{base}...HEAD")
    relativos = set()
    for nombre in filter(None, salida.split("\0")):
        ruta = (repositorio / nombre).resolve()
        if ruta.is_relative_to(raiz):
            relativos.add(ruta.relative_to(raiz).as_posix())
    return relativos
