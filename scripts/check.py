#!/usr/bin/env python3
"""Puerta de calidad del proyecto (Definition of Done).

Ninguna tarea se cierra ni se abre un PR mientras este script no termine con código 0.

Uso (desde la raíz del repositorio):
    python3 scripts/check.py              # revisa lo que cambió respecto a origin/dev
    python3 scripts/check.py --todo       # revisa todos los servicios
    python3 scripts/check.py --base origin/main

Controles:
  1. pre-commit sobre los archivos cambiados (formato, YAML/JSON, claves privadas, ruff).
  2. Por cada microservicio cambiado: lint, formato y pruebas. Si cambió security/, las pruebas del motor.
  3. Código duplicado con jscpd (umbral en .jscpd.json).
  4. Skills sincronizadas entre .agents/skills y .claude/skills.
  5. vulnminer sobre los archivos de services/ que cambiaron (todo services/ con --todo): 0 hallazgos.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_SERVICIOS = RAIZ / "services"
CARPETA_VULNMINER = RAIZ / "security" / "vulnminer"


@dataclass
class Servicio:
    nombre: str
    tipo: str  # "node" o "python"

    @property
    def ruta(self) -> Path:
        return CARPETA_SERVICIOS / self.nombre


SERVICIOS = [
    Servicio("auth", "node"),
    Servicio("productos", "python"),
    Servicio("pedidos", "node"),
]


@dataclass
class Control:
    nombre: str
    estado: str = "OK"  # "OK", "FALLA" u "OMITIDO"
    detalle: str = ""
    salida: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------------------


def ejecutar(comando: list[str], cwd: Path = RAIZ, env: dict | None = None) -> tuple[int, str]:
    ruta = shutil.which(comando[0]) or comando[0]
    entorno = {**os.environ, **(env or {})}
    try:
        proc = subprocess.run(
            [ruta, *comando[1:]],
            cwd=cwd,
            env=entorno,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        return 127, f"no se pudo ejecutar {comando[0]}: {error}"
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def git(*argumentos: str) -> str:
    codigo, salida = ejecutar(["git", *argumentos])
    return salida if codigo == 0 else ""


def referencia_base(pedida: str | None) -> str | None:
    candidatas = [pedida] if pedida else ["origin/dev", "origin/main"]
    for ref in candidatas:
        if ref and git("rev-parse", "--verify", "--quiet", ref):
            return ref
    return None


def archivos_cambiados(base: str | None) -> list[str]:
    nombres: set[str] = set()
    if base:
        nombres.update(git("diff", "--name-only", f"{base}...HEAD").splitlines())
    nombres.update(git("diff", "--name-only", "HEAD").splitlines())
    nombres.update(git("ls-files", "--others", "--exclude-standard").splitlines())
    return sorted(n for n in nombres if n and (RAIZ / n).exists())


def ultimas_lineas(texto: str, cantidad: int = 25) -> list[str]:
    return texto.splitlines()[-cantidad:]


def python_de(carpeta: Path) -> str:
    """Intérprete del entorno virtual de la carpeta (.venv) o, si no existe, el actual."""
    venv = carpeta / ".venv" / ("Scripts" if os.name == "nt" else "bin") / "python"
    return str(venv) if venv.exists() else sys.executable


# --------------------------------------------------------------------------------------
# Controles
# --------------------------------------------------------------------------------------


def control_pre_commit(archivos: list[str]) -> Control:
    control = Control("pre-commit (archivos cambiados)")
    if not archivos:
        control.estado, control.detalle = "OMITIDO", "no hay archivos cambiados"
        return control
    if shutil.which("pre-commit") is None:
        control.estado, control.detalle = (
            "FALLA",
            "pre-commit no está instalado (uv tool install pre-commit)",
        )
        return control
    # La protección de ramas la aplica el hook de commit; aquí solo interesa la calidad.
    codigo, salida = ejecutar(
        ["pre-commit", "run", "--files", *archivos],
        env={"SKIP": "no-commit-to-branch"},
    )
    if codigo != 0:
        control.estado, control.detalle = (
            "FALLA",
            "pre-commit encontró problemas (puede haber corregido archivos)",
        )
        control.salida = ultimas_lineas(salida)
    return control


def comandos_servicio(servicio: Servicio) -> list[tuple[str, list[str]]]:
    if servicio.tipo == "node":
        return [
            ("lint", ["npm", "run", "lint"]),
            ("formato", ["npm", "run", "format:check"]),
            ("pruebas", ["npm", "test"]),
        ]
    python = python_de(servicio.ruta)
    return [
        ("lint", [python, "-m", "ruff", "check", "."]),
        ("formato", [python, "-m", "ruff", "format", "--check", "."]),
        ("pruebas", [python, "-m", "pytest", "-q"]),
    ]


def preparar_dependencias(servicio: Servicio) -> str | None:
    """Instala dependencias de Node si faltan. Devuelve un error o None."""
    if servicio.tipo != "node" or (servicio.ruta / "node_modules").exists():
        return None
    comando = ["npm", "ci"] if (servicio.ruta / "package-lock.json").exists() else ["npm", "install"]
    codigo, salida = ejecutar(comando, cwd=servicio.ruta)
    return None if codigo == 0 else f"falló {' '.join(comando)}: {salida[-300:]}"


def control_servicio(servicio: Servicio) -> Control:
    control = Control(f"servicio {servicio.nombre}")
    marcador = "package.json" if servicio.tipo == "node" else "pyproject.toml"
    if not (servicio.ruta / marcador).exists():
        control.estado, control.detalle = (
            "OMITIDO",
            f"aún no existe services/{servicio.nombre}/{marcador}",
        )
        return control
    error = preparar_dependencias(servicio)
    if error:
        control.estado, control.detalle = "FALLA", error
        return control
    for etapa, comando in comandos_servicio(servicio):
        codigo, salida = ejecutar(comando, cwd=servicio.ruta)
        if codigo != 0:
            control.estado, control.detalle = (
                "FALLA",
                f"falló {etapa}: {' '.join(comando[-3:])}",
            )
            control.salida = ultimas_lineas(salida)
            return control
    control.detalle = "lint, formato y pruebas OK"
    return control


def control_duplicados() -> Control:
    control = Control("código duplicado (jscpd)")
    if not CARPETA_SERVICIOS.exists():
        control.estado, control.detalle = "OMITIDO", "aún no existe services/"
        return control
    codigo, salida = ejecutar(["npx", "--yes", "jscpd@4", "--config", ".jscpd.json"])
    if codigo != 0:
        control.estado, control.detalle = (
            "FALLA",
            "duplicación por encima del umbral de .jscpd.json",
        )
        control.salida = ultimas_lineas(salida)
    else:
        control.detalle = "por debajo del umbral"
    return control


def diferencias_directorios(comparacion: filecmp.dircmp) -> list[str]:
    diferencias = [
        *comparacion.left_only,
        *comparacion.right_only,
        *comparacion.diff_files,
    ]
    for sub in comparacion.subdirs.values():
        diferencias.extend(diferencias_directorios(sub))
    return diferencias


def control_skills() -> Control:
    """Las skills del proyecto (.agents/skills) deben existir idénticas en .claude/skills.

    .claude/skills puede tener skills adicionales de herramientas (por ejemplo graphify).
    """
    control = Control("skills sincronizadas (.agents ↔ .claude)")
    codex, claude = RAIZ / ".agents" / "skills", RAIZ / ".claude" / "skills"
    if not codex.exists() or not claude.exists():
        control.estado, control.detalle = (
            "FALLA",
            "falta .agents/skills o .claude/skills",
        )
        return control
    diferencias: list[str] = []
    for skill in sorted(p for p in codex.iterdir() if p.is_dir()):
        copia = claude / skill.name
        if not copia.is_dir():
            diferencias.append(f"{skill.name} (falta en .claude/skills)")
            continue
        diferencias += [f"{skill.name}/{d}" for d in diferencias_directorios(filecmp.dircmp(skill, copia))]
    if diferencias:
        control.estado = "FALLA"
        control.detalle = "las copias difieren; copia .agents/skills sobre .claude/skills"
        control.salida = diferencias
    return control


def control_pruebas_motor(archivos: list[str], todos: bool) -> Control:
    control = Control("pruebas del motor (security/tests)")
    if not (RAIZ / "security" / "tests").exists():
        control.estado, control.detalle = "OMITIDO", "aún no existe security/tests"
        return control
    if not todos and not any(a.startswith("security/") for a in archivos):
        control.estado, control.detalle = "OMITIDO", "security/ no cambió"
        return control
    python = python_de(RAIZ / "security")
    codigo, salida = ejecutar([python, "-m", "pytest", "-q", "security/tests"])
    if codigo != 0:
        control.estado = "FALLA"
        control.detalle = "fallaron las pruebas (ver docs/PLAN.md, «Entornos de Python»)"
        control.salida = ultimas_lineas(salida)
    else:
        control.detalle = ultimas_lineas(salida, 1)[0] if salida else "OK"
    return control


def control_vulnminer(base: str | None, todos: bool) -> Control:
    """Analiza services/ con el motor del repositorio, como lo hará el pipeline.

    Con una base de comparación solo revisa los archivos modificados (modo diff). Revisa todo services/
    con --todo, sin remoto o si hay cambios sin commit (el modo diff solo ve commits).
    Decide por el código de salida (Tabla 1 del enunciado).
    """
    control = Control("vulnminer (0 hallazgos en services/)")
    if not CARPETA_VULNMINER.exists():
        control.estado, control.detalle = "OMITIDO", "el motor se incorpora en la tarea T1.1"
        return control
    if not CARPETA_SERVICIOS.exists():
        control.estado, control.detalle = "OMITIDO", "aún no existe services/"
        return control
    carpeta_reporte = RAIZ / "reportes" / "check"
    reporte = carpeta_reporte / "analisis.json"
    reporte.unlink(missing_ok=True)
    comando = [
        python_de(RAIZ / "security"),
        "-m",
        "vulnminer",
        "scan",
        str(CARPETA_SERVICIOS),
        "--format",
        "json",
        "--output",
        str(carpeta_reporte),
        "--fail-on",
        "cualquiera",
        "-q",
    ]
    sin_commit = bool(git("status", "--porcelain", "--", "services").strip())
    modo_diff = bool(base) and not todos and not sin_commit
    if modo_diff:
        comando += ["--base", base]
    codigo, salida = ejecutar(comando, cwd=RAIZ / "security")
    if codigo not in (0, 1) or not reporte.exists():
        control.estado, control.detalle = "FALLA", f"error de ejecución del motor (código {codigo})"
        control.salida = ultimas_lineas(salida)
        return control
    resumen = json.loads(reporte.read_text(encoding="utf-8"))["resumen"]
    if codigo == 1:
        control.estado = "FALLA"
        control.detalle = f"{resumen['hallazgos']} hallazgo(s); revisa reportes/check/analisis.json"
    else:
        alcance = (
            "modificados" if modo_diff else "de services/, hay cambios sin commit" if sin_commit else "de services/"
        )
        control.detalle = f"sin hallazgos ({resumen['archivos_analizados']} archivo(s) {alcance})"
    return control


# --------------------------------------------------------------------------------------
# Programa principal
# --------------------------------------------------------------------------------------


def servicios_a_revisar(archivos: list[str], todos: bool) -> list[Servicio]:
    if todos:
        return SERVICIOS
    return [s for s in SERVICIOS if any(a.startswith(f"services/{s.nombre}/") for a in archivos)]


def imprimir(controles: list[Control], base: str | None) -> None:
    print(f"\nPuerta de calidad · base de comparación: {base or 'ninguna (sin remoto)'}\n")
    ancho = max(len(c.nombre) for c in controles)
    for c in controles:
        print(f"  [{c.estado:<7}] {c.nombre:<{ancho}}  {c.detalle}")
    for c in controles:
        if c.estado == "FALLA" and c.salida:
            print(f"\n--- {c.nombre} ---")
            print("\n".join(c.salida))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="referencia de git contra la que se comparan los cambios")
    parser.add_argument(
        "--todo",
        action="store_true",
        help="revisa todos los servicios, no solo los cambiados",
    )
    args = parser.parse_args()

    os.chdir(RAIZ)
    base = referencia_base(args.base)
    archivos = archivos_cambiados(base)

    controles = [control_pre_commit(archivos)]
    revisar = servicios_a_revisar(archivos, args.todo)
    controles += [control_servicio(s) for s in revisar] or [
        Control(
            "servicios",
            "OMITIDO",
            "ningún servicio cambió (usa --todo para revisarlos todos)",
        )
    ]
    controles += [
        control_duplicados(),
        control_skills(),
        control_pruebas_motor(archivos, args.todo),
        control_vulnminer(base, args.todo),
    ]

    imprimir(controles, base)
    fallas = [c for c in controles if c.estado == "FALLA"]
    if fallas:
        print(f"\n✗ {len(fallas)} control(es) fallaron. La tarea NO puede cerrarse.")
        return 1
    print("\n✓ Puerta de calidad superada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
