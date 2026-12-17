# devsecops-microservices-pipeline

Pipeline DevSecOps con GitHub Actions que detecta y clasifica vulnerabilidades (OWASP Top 10:2025 y
OWASP API Security Top 10:2023) mediante minería de datos en una arquitectura de microservicios.

> Proyecto Integrador Parcial II · Desarrollo de Software Seguro · ESPE
> Equipo: Jeancarlo Santi · Josue Solano · Alexander Toapanta

Cada Pull Request se valida de forma automática:

- se comprueba que respete el flujo de ramas `feature/*` → `dev` → `test` → `main`;
- se ejecutan las pruebas que corresponden a la rama destino;
- el modelo **vulnminer** analiza el código modificado de los microservicios.

Si el modelo encuentra una vulnerabilidad o no puede completar el análisis, el merge queda bloqueado y el equipo
recibe un aviso por Telegram. Las ramas protegidas solo aceptan cambios por Pull Request con todos los controles
en verde.

## Entregables

| # | Entregable | Ubicación |
|---|---|---|
| 1 | Repositorio | <https://github.com/Jeancarlospp/devsecops-microservices-pipeline> · versión estable [`v1.0.0`](https://github.com/Jeancarlospp/devsecops-microservices-pipeline/releases/tag/v1.0.0) |
| 2 | Modelo de minería de datos y su motor de ejecución | [`security/`](security/README.md) (modelo en `security/vulnminer/modelos/`) |
| 3 | Workflows de GitHub Actions | [`pipeline.yml`](.github/workflows/pipeline.yml) y [`release.yml`](.github/workflows/release.yml) |
| 4 | Protección de ramas | [`docs/RAMAS.md`](docs/RAMAS.md) y la exportación [`proteccion-ramas-principales.json`](docs/rulesets/proteccion-ramas-principales.json) |
| 5 | Diagrama de arquitectura | [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) |
| 6 | Instalación, configuración y ejecución | este archivo |
| 7 | Reportes del modelo | [`security/reportes/`](security/reportes/) (ejemplo JSON y HTML) y los artefactos `reporte-vulnminer-*` de cada run |
| 8 | Notificaciones de Telegram | [`docs/evidencias/`](docs/evidencias/README.md) (E02, E08 y E12) |
| 9 | Escenarios E01–E12 | [`docs/evidencias/`](docs/evidencias/README.md) |

## Arquitectura

| Componente | Ubicación | Tecnología |
|---|---|---|
| Motor de análisis vulnminer (modelo SEMMA) | `security/vulnminer/` | Python 3.12 · scikit-learn |
| Microservicio `auth` (registro, login, JWT y roles) | `services/auth/` | TypeScript · NestJS |
| Microservicio `productos` (catálogo y stock) | `services/productos/` | Python · FastAPI |
| Microservicio `pedidos` (compras de los clientes) | `services/pedidos/` | JavaScript · Express |
| Pipeline de control y release | `.github/workflows/` | GitHub Actions |
| Scripts del pipeline (validación de ramas, control, Telegram, e2e) | `scripts/` | Python 3.12 |

Los diagramas del flujo de ramas, del pipeline, de la integración del modelo, de las notificaciones y de los
microservicios están en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md). El contrato de la API está en
[`docs/API.md`](docs/API.md).

## Requisitos

| Herramienta | Versión | Uso |
|---|---|---|
| Git | ≥ 2.40 | Clonar el repositorio |
| Docker y Docker Compose | Compose v2 | Levantar los microservicios y ejecutar las pruebas e2e |
| Python | 3.12 | Motor vulnminer, servicio `productos` y scripts |
| uv | reciente | Crear los entornos virtuales de Python |
| Node.js y npm | ≥ 20 | Servicios `auth` y `pedidos` |

Para solo levantar los servicios basta con Git y Docker. La instalación de cada herramienta en Windows y Linux está
en [`docs/ENTORNO.md`](docs/ENTORNO.md).

## Instalación

```bash
git clone https://github.com/Jeancarlospp/devsecops-microservices-pipeline.git
cd devsecops-microservices-pipeline
```

Dependencias para ejecutar las pruebas y el modelo fuera de Docker:

```bash
uv venv --python 3.12 security/.venv
uv pip install --python security/.venv -r security/requirements-dev.txt
uv venv --python 3.12 services/productos/.venv
uv pip install --python services/productos/.venv -e "services/productos[dev]"
npm ci --prefix services/auth
npm ci --prefix services/pedidos
```

## Configuración

### Variables de entorno de los microservicios

```bash
cp .env.example .env
```

| Variable | Uso | Requisito |
|---|---|---|
| `JWT_SECRET` | Secreto HS256 compartido por los tres servicios | Mínimo 32 caracteres: `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `ADMIN_EMAIL` | Administrador inicial que crea `auth` al arrancar | Correo válido |
| `ADMIN_PASSWORD` | Contraseña de ese administrador | Mínimo 12 caracteres |

Los valores de ejemplo no sirven a propósito: los servicios no arrancan hasta reemplazarlos. `.env` está en
`.gitignore` y nunca se sube al repositorio.

### Secretos de GitHub Actions

En **Settings → Secrets and variables → Actions** se crean dos secretos de repositorio:

| Secreto | Valor |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token del bot entregado por `@BotFather` |
| `TELEGRAM_CHAT_ID` | Identificador del grupo del equipo, con el bot agregado como miembro |

Solo el job `notificar-telegram` los recibe. Si Telegram falla, el error queda como advertencia en el log y el merge
sigue bloqueado.

### Protección de ramas

1. Crear las ramas `dev` y `test` desde `main`, y dejar `dev` como rama por defecto.
2. En **Settings → Rules → Rulesets → New ruleset → Import a ruleset**, importar
   `docs/rulesets/proteccion-ramas-principales.json`. Protege `dev`, `test` y `main`:
   - solo Pull Request;
   - una aprobación y revisión de Code Owners;
   - checks obligatorios `validar-ramas` y `control-seguridad`;
   - sin borrado ni force push;
   - sin excepciones (`bypass_actors` vacío).
3. Los dueños de cada ruta están en [`.github/CODEOWNERS`](.github/CODEOWNERS).

El detalle de cada regla y cómo comprobarla está en [`docs/RAMAS.md`](docs/RAMAS.md).

## Ejecución

### Microservicios

```bash
docker compose up --build -d
docker compose ps            # los tres servicios deben quedar "healthy"
docker compose down -v       # detiene los servicios y borra sus datos
```

| Servicio | URL | Comprobación |
|---|---|---|
| `auth` | `http://127.0.0.1:3001` | `GET /health` |
| `productos` | `http://127.0.0.1:8000` | `GET /health` |
| `pedidos` | `http://127.0.0.1:3002` | `GET /health` |

Los puertos solo se publican en `127.0.0.1`. Los endpoints, roles y errores están en [`docs/API.md`](docs/API.md).

### Pruebas de los microservicios

```bash
cd services/auth && npm run lint && npm test && cd ../..
cd services/pedidos && npm run lint && npm test && cd ../..
cd services/productos && .venv/bin/ruff check . && .venv/bin/python -m pytest && cd ../..
```

Cada servicio también ejecuta sus suites por separado: `npm run test:unit`, `test:integration`, `test:api` y
`test:auth` en Node; `pytest tests/unit`, `tests/integration`, `tests/api` y `tests/auth` en Python. En Windows se
usa `.venv\Scripts\python` en lugar de `.venv/bin/python`.

### Pruebas e2e entre servicios

```bash
python3 scripts/e2e.py                                   # Windows: py -3.12 scripts/e2e.py
```

El script levanta los tres servicios con Docker Compose y prueba el flujo completo: registro, login, compra, stock
insuficiente y autorización entre servicios. Al terminar elimina los contenedores y los datos. No usa el `.env`:
genera uno temporal con secretos aleatorios. Necesita el entorno de `productos` instalado y los puertos 3001, 8000 y
3002 libres.

### Modelo vulnminer

Se ejecuta desde la carpeta `security/`:

```bash
cd security
.venv/bin/python -m vulnminer info                                    # modelo, métricas y umbrales
.venv/bin/python -m vulnminer scan ../services --output ../reportes   # proyecto completo, reporte JSON y HTML
.venv/bin/python -m vulnminer scan ../services --base origin/dev      # solo los archivos modificados (git diff)
```

| Código de salida | Significado | Efecto en el pipeline |
|---|---|---|
| 0 | Sin vulnerabilidades | Continúa |
| 1 | Vulnerabilidades detectadas | Bloquea el merge y notifica por Telegram |
| 2 | Error en el análisis (incluye un modelo cuya huella SHA256 no coincide) | Bloquea el merge y notifica por Telegram |

El formato del reporte, las opciones del motor y la verificación de integridad del modelo están en
[`security/README.md`](security/README.md).

### Pipeline en GitHub Actions

El pipeline se ejecuta al abrir, actualizar, reabrir o editar un Pull Request hacia `dev`, `test` o `main`. Los
controles dependen de la rama destino:

| Rama destino | Origen permitido | Pruebas | Análisis vulnminer | Controles adicionales |
|---|---|---|---|---|
| `dev` | `feature/*` | Unitarias e integración | Archivos modificados | |
| `test` | `dev` | Unitarias, integración, API, autenticación y autorización | Archivos modificados | e2e con Docker Compose |
| `main` | `test` | Igual que `test` | Proyecto completo | e2e y validación final (procedencia, huella del modelo y protección de ramas) |

Cada run publica el reporte del modelo como artefacto durante 30 días y deja un resumen en el *Job Summary*. Al
integrar en `main`, `release.yml` crea la etiqueta y la release de la versión estable, empezando en `v1.0.0`.

## Estructura del repositorio

```text
.github/workflows/   pipeline de control y release
.github/CODEOWNERS   dueños de cada ruta
security/            motor vulnminer, modelo entrenado, pruebas y reportes de ejemplo
services/            microservicios auth, productos y pedidos
scripts/             validación de ramas, control de seguridad, Telegram, e2e y controles locales
docs/                arquitectura, API, ramas, evidencias de los escenarios y enunciado
docker-compose.yml   orquestación de los tres microservicios
```

## Documentación del equipo

| Documento | Contenido |
|---|---|
| [`docs/ENUNCIADO.md`](docs/ENUNCIADO.md) | Enunciado del proyecto |
| [`docs/PLAN.md`](docs/PLAN.md) | Tareas, responsables, ramas y estado de cada fase |
| [`docs/ENTORNO.md`](docs/ENTORNO.md) | Entorno de desarrollo en Windows y Linux |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Flujo de ramas, commits y Pull Requests |
| [`AGENTS.md`](AGENTS.md) | Reglas para los asistentes de IA usados en el desarrollo |
