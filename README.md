# devsecops-microservices-pipeline

Pipeline DevSecOps con GitHub Actions que detecta y clasifica vulnerabilidades (OWASP Top 10:2025 y
OWASP API Security Top 10:2023) mediante minería de datos en una arquitectura de microservicios.

> Proyecto Integrador Parcial II · Desarrollo de Software Seguro · ESPE
> Equipo: Jeancarlo Santi · Josue Solano · Alexander Toapanta

## Empieza aquí

| Orden | Documento | Contenido |
|---|---|---|
| 1 | [`docs/ENUNCIADO.md`](docs/ENUNCIADO.md) | Enunciado completo del docente: lo que se debe cumplir |
| 2 | [`docs/ENTORNO.md`](docs/ENTORNO.md) | Herramientas obligatorias e instalación en Windows y Linux |
| 3 | [`docs/PLAN.md`](docs/PLAN.md) | Tareas, responsables, ramas, commits, PRs y criterios de aceptación |
| 4 | [`CONTRIBUTING.md`](CONTRIBUTING.md) | Flujo de ramas, commits y Pull Requests |
| 5 | [`AGENTS.md`](AGENTS.md) | Reglas para los asistentes de IA (Codex y Claude Code) |

## Primeros pasos

```bash
git clone https://github.com/Jeancarlospp/devsecops-microservices-pipeline.git
cd devsecops-microservices-pipeline
git switch dev
pre-commit install
graphify hook install
graphify update .
python3 scripts/verificar_entorno.py        # Windows: py -3.12 scripts/verificar_entorno.py
```

No empieces ninguna tarea hasta que `verificar_entorno.py` termine con código 0.

## Arquitectura

| Componente | Ubicación | Tecnología |
|---|---|---|
| Microservicio `auth` | `services/auth/` | TypeScript · NestJS |
| Microservicio `productos` | `services/productos/` | Python · FastAPI |
| Microservicio `pedidos` | `services/pedidos/` | JavaScript · Express |
| Motor de análisis (modelo SEMMA) | `security/vulnminer/` | Python · scikit-learn |
| Pipeline | `.github/workflows/` | GitHub Actions |
| Notificaciones | `scripts/notificar_telegram.py` | Telegram Bot API |

> La documentación de instalación, configuración y ejecución de la solución se completa en la fase F5 del plan.
