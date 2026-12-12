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

| Componente | Ubicación | Tecnología | Estado |
|---|---|---|---|
| Motor de análisis (modelo SEMMA) | `security/vulnminer/` | Python · scikit-learn | ✅ F1 (T1.1–T1.5) |
| Contrato de API y `docker-compose.yml` | `docs/API.md` | Docker Compose | ✅ T2.0 |
| Microservicio `auth` | `services/auth/` | TypeScript · NestJS | ✅ T2.1 |
| Microservicio `productos` | `services/productos/` | Python · FastAPI | ✅ T2.2 |
| Microservicio `pedidos` | `services/pedidos/` | JavaScript · Express | ✅ T2.3 |
| Pruebas e2e entre servicios | `scripts/e2e.py` | Python · Docker Compose | ✅ T2.4 |
| Pipeline | `.github/workflows/` | GitHub Actions | ✅ F3 completa (T3.1–T3.6) |
| Notificaciones | `scripts/notificar_telegram.py` | Telegram Bot API | ✅ T3.4 |
| Evidencias de los escenarios | [`docs/evidencias/`](docs/evidencias/README.md) | Markdown y capturas | 🔄 10 de 12 (E06 y E07 con F5) |

El estado oficial de cada tarea (✅ solo cuando su PR está mergeado en `dev`) está en
[`docs/PLAN.md`](docs/PLAN.md#resumen-y-estado).


## Pruebas en GitHub Actions

El job `validar-ramas` comprueba primero la ruta del PR. Después se ejecutan en paralelo el build y las pruebas
de los servicios, las pruebas de `security/` y `scripts/`, y el análisis de seguridad con vulnminer.

El job `analisis-vulnminer` analiza los archivos que cambia el PR (`git diff` contra la rama destino), bloquea el merge
con código 1 (vulnerabilidades) o 2 (error del análisis), publica el reporte JSON y HTML como artefacto durante 30 días
y deja el resumen en el *Job Summary* del run. El motor y la huella del modelo salen siempre de la rama destino (o de `dev`), nunca del PR; el modelo del PR se
verifica contra esa huella antes de cargarlo.

Si el análisis bloquea el PR, el job `notificar-telegram` avisa al grupo del equipo con los diez datos de la sección
4.5 del enunciado (repositorio, desarrollador, commit, PR, ramas, microservicios, cantidad, categorías y severidades,
estado y enlace al run), sin fragmentos de código. Usa los secretos `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`; si
Telegram falla, el error queda como advertencia en el log y el merge sigue bloqueado igual.

El job `control-seguridad` reúne el resultado de todos los controles y es el check que exige la protección de ramas:
falla si alguno falló o se omitió sin corresponder a la rama destino. Hacia `main`, además, el análisis cubre el
proyecto completo y el job `validacion-final` comprueba que el PR venga de `test`, que las pruebas y el análisis hayan
pasado, que el modelo coincida con su huella y que las ramas sigan protegidas. Al integrar en `main`, el workflow
`release.yml` registra la versión estable (etiqueta y release, empezando en `v1.0.0`).

| Base del PR | Pruebas por servicio | Pruebas entre servicios |
|---|---|---|
| `dev` | Unitarias e integración | |
| `test`, `main` | Unitarias, integración, API, autenticación y autorización | e2e con Docker Compose, después del build y las pruebas de los servicios |

## Pruebas e2e

Levantan los tres microservicios con Docker Compose, prueban el flujo completo (registro, login, compra,
stock insuficiente y autorización entre servicios) y al terminar eliminan contenedores y datos.

```bash
uv venv --python 3.12 services/productos/.venv          # solo la primera vez
uv pip install --python services/productos/.venv -e "services/productos[dev]"
python3 scripts/e2e.py                                   # Windows: py -3.12 scripts/e2e.py
```

Requisitos: Docker en ejecución y los puertos 3001, 8000 y 3002 libres en `127.0.0.1` (el script lo
comprueba antes de empezar). No usa tu `.env`: genera uno temporal con secretos aleatorios.

> La documentación de instalación, configuración y ejecución de la solución se completa en la fase F5 del plan.
