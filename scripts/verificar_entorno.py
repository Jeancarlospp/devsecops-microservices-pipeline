#!/usr/bin/env python3
"""Verifica que la máquina tenga todo lo necesario para trabajar en el proyecto.

Uso (desde la raíz del repositorio):
    Linux / macOS:  python3 scripts/verificar_entorno.py
    Windows:        py -3.12 scripts/verificar_entorno.py

Termina con código 0 si todo lo obligatorio está listo y con 1 si falta algo.
Solo usa la biblioteca estándar para poder ejecutarse incluso con un entorno incompleto.
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SISTEMA = platform.system()  # "Windows", "Linux" o "Darwin"
ES_WINDOWS = SISTEMA == "Windows"


@dataclass
class Resultado:
    nombre: str
    estado: str  # "OK", "FALTA" o "AVISO"
    detalle: str
    solucion: str = ""


def ejecutar(*comando: str, cwd: Path | None = None) -> tuple[int, str]:
    """Ejecuta un comando y devuelve (código, salida). Código 127 si no existe."""
    ruta = shutil.which(comando[0])
    if ruta is None:
        return 127, ""
    try:
        proc = subprocess.run(
            [ruta, *comando[1:]],
            cwd=cwd or RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, str(error)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def version_de(texto: str) -> tuple[int, ...] | None:
    coincidencia = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", texto)
    if not coincidencia:
        return None
    return tuple(int(parte) for parte in coincidencia.groups() if parte is not None)


def instalar(windows: str, linux: str) -> str:
    return windows if ES_WINDOWS else linux


# --------------------------------------------------------------------------------------
# Comprobaciones de herramientas
# --------------------------------------------------------------------------------------


def herramienta(
    nombre: str,
    comando: list[str],
    minima: tuple[int, ...] | None,
    solucion: str,
) -> Resultado:
    codigo, salida = ejecutar(*comando)
    if codigo == 127:
        return Resultado(nombre, "FALTA", "no está instalado o no está en el PATH", solucion)
    if codigo != 0:
        return Resultado(nombre, "FALTA", f"error al ejecutarlo: {salida[:80]}", solucion)
    version = version_de(salida)
    texto_version = ".".join(map(str, version)) if version else salida.splitlines()[0][:40]
    if minima and version and version < minima:
        requerida = ".".join(map(str, minima))
        return Resultado(
            nombre,
            "FALTA",
            f"versión {texto_version}; se requiere ≥ {requerida}",
            solucion,
        )
    return Resultado(nombre, "OK", texto_version)


def python_312() -> Resultado:
    """El proyecto necesita Python 3.12 (versión con la que se entrenó el modelo).

    No hace falta que este script corra con 3.12: basta con que esté instalado.
    """
    if sys.version_info[:2] == (3, 12):
        return Resultado("Python 3.12", "OK", f"{platform.python_version()} (intérprete actual)")
    candidatos = [
        ["py", "-3.12", "--version"],
        ["python3.12", "--version"],
        ["uv", "python", "find", "3.12"],
    ]
    for comando in candidatos:
        codigo, salida = ejecutar(*comando)
        if codigo == 0 and salida:
            return Resultado("Python 3.12", "OK", f"disponible ({' '.join(comando[:-1] or comando)})")
    return Resultado(
        "Python 3.12",
        "FALTA",
        f"no se encontró Python 3.12 (este script corre con {platform.python_version()})",
        instalar(
            "winget install -e --id Python.Python.3.12  (luego usa: py -3.12)",
            "uv python install 3.12",
        ),
    )


def docker_activo() -> Resultado:
    nombre = "Docker (servicio activo)"
    if shutil.which("docker") is None:
        return Resultado(nombre, "FALTA", "Docker no está instalado", "ver fila Docker")
    codigo, _ = ejecutar("docker", "info")
    if codigo != 0:
        return Resultado(
            nombre,
            "FALTA",
            "Docker está instalado pero no responde",
            instalar(
                "Abre Docker Desktop y espera a que diga 'Engine running'",
                "sudo systemctl start docker  y  sudo usermod -aG docker $USER (cierra sesión y vuelve a entrar)",
            ),
        )
    return Resultado(nombre, "OK", "responde")


def gh_autenticado() -> Resultado:
    codigo, salida = ejecutar("gh", "auth", "status")
    if codigo == 127:
        return Resultado(
            "GitHub CLI (sesión)",
            "FALTA",
            "gh no está instalado",
            "ver fila GitHub CLI",
        )
    if codigo != 0:
        return Resultado("GitHub CLI (sesión)", "FALTA", "no has iniciado sesión", "gh auth login")
    cuenta = re.search(r"account (\S+)", salida)
    return Resultado("GitHub CLI (sesión)", "OK", cuenta.group(1) if cuenta else "sesión iniciada")


def asistente_ia() -> Resultado:
    disponibles = [nombre for nombre in ("claude", "codex") if shutil.which(nombre)]
    if not disponibles:
        return Resultado(
            "Asistente IA (Claude Code o Codex)",
            "FALTA",
            "no se encontró 'claude' ni 'codex'",
            instalar(
                "Codex: npm install -g @openai/codex  |  Claude Code: irm https://claude.ai/install.ps1 | iex",
                "Codex: npm install -g @openai/codex  |  Claude Code: curl -fsSL https://claude.ai/install.sh | bash",
            ),
        )
    return Resultado("Asistente IA (Claude Code o Codex)", "OK", ", ".join(disponibles))


# --------------------------------------------------------------------------------------
# Comprobaciones de git y del clon
# --------------------------------------------------------------------------------------


def git_identidad() -> Resultado:
    _, nombre = ejecutar("git", "config", "user.name")
    _, correo = ejecutar("git", "config", "user.email")
    if not nombre or not correo:
        return Resultado(
            "Git (identidad)",
            "FALTA",
            "falta user.name o user.email",
            'git config --global user.name "Tu Nombre"  y  git config --global user.email "tu@correo"',
        )
    return Resultado("Git (identidad)", "OK", nombre)


def git_finales_de_linea() -> Resultado | None:
    if not ES_WINDOWS:
        return None
    _, valor = ejecutar("git", "config", "core.autocrlf")
    if valor.lower() == "true":
        return Resultado(
            "Git (finales de línea)",
            "AVISO",
            "core.autocrlf=true; el repo usa LF (.gitattributes)",
            "git config --global core.autocrlf input",
        )
    return Resultado("Git (finales de línea)", "OK", valor or "sin definir (usa .gitattributes)")


def es_repositorio() -> Resultado:
    if not (RAIZ / ".git").exists():
        return Resultado(
            "Repositorio clonado",
            "FALTA",
            f"{RAIZ} no es un clon de git",
            "git clone https://github.com/Jeancarlospp/devsecops-microservices-pipeline.git",
        )
    return Resultado("Repositorio clonado", "OK", str(RAIZ))


def hook_instalado(nombre: str, archivo: str, marca: str, solucion: str) -> Resultado:
    codigo, ruta_hooks = ejecutar("git", "rev-parse", "--git-path", "hooks")
    carpeta = (RAIZ / ruta_hooks) if codigo == 0 and ruta_hooks else RAIZ / ".git" / "hooks"
    hook = carpeta / archivo
    if hook.exists() and marca in hook.read_text(encoding="utf-8", errors="replace"):
        return Resultado(nombre, "OK", f"{archivo} instalado")
    return Resultado(nombre, "FALTA", f"no hay hook {archivo}", solucion)


def grafo_construido() -> Resultado:
    if (RAIZ / "graphify-out" / "graph.json").exists():
        return Resultado("Grafo de graphify", "OK", "graphify-out/graph.json")
    return Resultado("Grafo de graphify", "FALTA", "aún no se generó el grafo", "graphify update .")


# --------------------------------------------------------------------------------------
# Programa principal
# --------------------------------------------------------------------------------------


def comprobaciones() -> list[Callable[[], Resultado | None]]:
    return [
        es_repositorio,
        lambda: herramienta(
            "Git",
            ["git", "--version"],
            (2, 40),
            instalar("winget install -e --id Git.Git", "sudo apt install -y git"),
        ),
        git_identidad,
        git_finales_de_linea,
        python_312,
        lambda: herramienta(
            "uv",
            ["uv", "--version"],
            None,
            instalar(
                "winget install -e --id astral-sh.uv",
                "curl -LsSf https://astral.sh/uv/install.sh | sh",
            ),
        ),
        lambda: herramienta(
            "Node.js",
            ["node", "--version"],
            (20, 0),
            instalar(
                "winget install -e --id OpenJS.NodeJS.LTS",
                "curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs",
            ),
        ),
        lambda: herramienta("npm", ["npm", "--version"], (9, 0), "se instala junto con Node.js"),
        lambda: herramienta(
            "Docker",
            ["docker", "--version"],
            None,
            instalar(
                "winget install -e --id Docker.DockerDesktop  (requiere WSL2: wsl --install)",
                "https://docs.docker.com/engine/install/ (Docker Engine + plugin compose)",
            ),
        ),
        lambda: herramienta(
            "Docker Compose",
            ["docker", "compose", "version"],
            (2, 0),
            instalar("viene con Docker Desktop", "sudo apt install -y docker-compose-plugin"),
        ),
        docker_activo,
        lambda: herramienta(
            "GitHub CLI",
            ["gh", "--version"],
            None,
            instalar("winget install -e --id GitHub.cli", "sudo apt install -y gh"),
        ),
        gh_autenticado,
        lambda: herramienta("graphify", ["graphify", "--version"], None, "uv tool install graphifyy"),
        lambda: herramienta(
            "pre-commit",
            ["pre-commit", "--version"],
            None,
            "uv tool install pre-commit",
        ),
        asistente_ia,
        lambda: hook_instalado(
            "Hook pre-commit",
            "pre-commit",
            "pre-commit",
            "pre-commit install",
        ),
        lambda: hook_instalado(
            "Hook de graphify",
            "post-commit",
            "graphify",
            "graphify hook install",
        ),
        grafo_construido,
    ]


def imprimir(resultados: list[Resultado]) -> None:
    ancho = max(len(r.nombre) for r in resultados)
    print(f"\nEntorno detectado: {SISTEMA} {platform.release()} · Python {platform.python_version()}\n")
    for r in resultados:
        print(f"  [{r.estado:<5}] {r.nombre:<{ancho}}  {r.detalle}")
    pendientes = [r for r in resultados if r.estado != "OK" and r.solucion]
    if pendientes:
        print("\nCómo resolver lo pendiente:")
        for r in pendientes:
            print(f"  - {r.nombre}: {r.solucion}")
        print("\nGuía completa: docs/ENTORNO.md")


def main() -> int:
    os.chdir(RAIZ)
    resultados = [r for r in (comprobar() for comprobar in comprobaciones()) if r is not None]
    imprimir(resultados)
    faltan = [r for r in resultados if r.estado == "FALTA"]
    if faltan:
        print(f"\n✗ Faltan {len(faltan)} requisito(s) obligatorio(s). No empieces ninguna tarea todavía.")
        return 1
    print("\n✓ Entorno listo. Puedes empezar con la skill iniciar-tarea.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
