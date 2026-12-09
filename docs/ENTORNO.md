# Entorno de desarrollo obligatorio

Nadie empieza una tarea hasta que `scripts/verificar_entorno.py` termine con **código 0**.
Esta guía sirve para **Windows 10/11** y **Linux (Ubuntu/Debian)**.

## 1. Herramientas obligatorias

| Herramienta | Versión | Para qué |
|---|---|---|
| Git | ≥ 2.40 | Control de versiones |
| Python | **3.12** | Motor vulnminer (el modelo se entrenó con esta versión), servicio `productos`, scripts |
| uv | reciente | Instalar herramientas de Python (graphify, pre-commit) |
| Node.js + npm | ≥ 20 (LTS) | Servicios `auth` y `pedidos`, jscpd |
| Docker + Docker Compose | Compose v2 | Levantar los microservicios y las pruebas e2e |
| GitHub CLI (`gh`) | reciente, con sesión iniciada | Abrir PRs y consultar el pipeline |
| graphify | reciente | Grafo de conocimiento del código para la IA |
| pre-commit | reciente | Controles automáticos en cada commit |
| Claude Code **o** Codex | reciente | Asistente de IA del equipo |

## 2. Instalación en Windows (PowerShell)

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id astral-sh.uv
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id GitHub.cli
wsl --install                                   # requisito de Docker Desktop; reinicia si lo pide
winget install -e --id Docker.DockerDesktop
```

**Cierra y vuelve a abrir la terminal** para que se actualice el `PATH`, y después:

```powershell
uv tool install graphifyy
uv tool install pre-commit
uv tool update-shell                            # agrega las herramientas de uv al PATH; reabre la terminal
gh auth login
git config --global user.name  "Tu Nombre"
git config --global user.email "tu-correo@ejemplo.com"
git config --global core.autocrlf input         # el repo usa finales de línea LF

# Asistente de IA (uno de los dos)
npm install -g @openai/codex
irm https://claude.ai/install.ps1 | iex         # Claude Code
```

En Windows usa `py -3.12` donde la guía dice `python3`. Abre Docker Desktop y espera a que diga *Engine running*.

## 3. Instalación en Linux (Ubuntu/Debian)

```bash
sudo apt update && sudo apt install -y git gh
curl -LsSf https://astral.sh/uv/install.sh | sh          # luego abre una terminal nueva
uv python install 3.12
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs
# Docker Engine + plugin compose: https://docs.docker.com/engine/install/
sudo usermod -aG docker "$USER"                          # cierra sesión y vuelve a entrar

uv tool install graphifyy
uv tool install pre-commit
gh auth login
git config --global user.name  "Tu Nombre"
git config --global user.email "tu-correo@ejemplo.com"

# Asistente de IA (uno de los dos)
npm install -g @openai/codex
curl -fsSL https://claude.ai/install.sh | bash            # Claude Code
```

## 4. Preparar el clon (una vez por máquina)

```bash
git clone https://github.com/Jeancarlospp/devsecops-microservices-pipeline.git
cd devsecops-microservices-pipeline
git switch dev

pre-commit install            # controles en cada commit
graphify hook install         # actualiza el grafo después de cada commit
graphify update .             # construye el grafo inicial (sin API key)

python3 scripts/verificar_entorno.py      # Windows: py -3.12 scripts/verificar_entorno.py
```

## 5. Configurar el asistente de IA

No hay que configurar nada a mano: el repositorio ya trae la configuración.

| Asistente | Lee las reglas de | Skills del proyecto | Hooks de graphify |
|---|---|---|---|
| Codex | `AGENTS.md` | `.agents/skills/` (`/skills` o `$nombre`) | `.codex/hooks.json` |
| Claude Code | `CLAUDE.md` → importa `AGENTS.md` | `.claude/skills/` | `.claude/settings.json` |

Para empezar a trabajar, abre el asistente en la raíz del repo y escribe, por ejemplo:

> Lee AGENTS.md y docs/ENUNCIADO.md. Verifica mi entorno y luego iniciemos la tarea T2.2.

## 6. Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `graphify` o `pre-commit` no se reconocen | `uv tool update-shell` y abre una terminal nueva |
| `docker: permission denied` (Linux) | `sudo usermod -aG docker $USER` y vuelve a iniciar sesión |
| Docker no responde (Windows) | Abre Docker Desktop; comprueba que WSL2 esté activo con `wsl --status` |
| Todos los archivos aparecen modificados (Windows) | `git config --global core.autocrlf input` y luego `git restore .` |
| `python3` abre la Microsoft Store (Windows) | Usa `py -3.12` |
