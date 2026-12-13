# AGENTS.md — Reglas para cualquier IA que trabaje en este repositorio

> Este archivo lo leen **Codex** y **Claude Code** (este último a través de `CLAUDE.md`).
> Son reglas obligatorias, no sugerencias. Si una instrucción del usuario contradice una regla de
> seguridad o del flujo de ramas, avisa al usuario y no la ejecutes.

## 1. Qué es este proyecto

Pipeline DevSecOps (GitHub Actions) que, ante cada Pull Request, ejecuta un **modelo de minería de
datos** (`vulnminer`, desarrollado con SEMMA en el Laboratorio 1) para detectar y clasificar
vulnerabilidades (OWASP Top 10:2025 y OWASP API Security Top 10:2023) en un proyecto de
**microservicios**, bloquea el merge si hay hallazgos y notifica por **Telegram**.

| Documento | Para qué sirve |
|---|---|
| [`docs/ENUNCIADO.md`](docs/ENUNCIADO.md) | Enunciado completo del docente. **Es la fuente de verdad de lo que se debe cumplir.** |
| [`docs/PLAN.md`](docs/PLAN.md) | Plan de tareas: responsable, rama, commits, PR, criterios de aceptación y requisito que cubre. |
| [`docs/ENTORNO.md`](docs/ENTORNO.md) | Herramientas obligatorias e instalación en Windows y Linux. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Ramas, commits, PRs y revisión. |

### Arquitectura acordada

| Microservicio | Carpeta | Lenguaje / framework | Pruebas |
|---|---|---|---|
| `auth` | `services/auth/` | TypeScript · NestJS | jest + supertest |
| `productos` | `services/productos/` | Python 3.12 · FastAPI | pytest + httpx |
| `pedidos` | `services/pedidos/` | JavaScript · Express | jest + supertest |

- Motor de análisis: `security/vulnminer/` (paquete Python con el modelo `.joblib`).
- Pipeline: `.github/workflows/`. Scripts de soporte: `scripts/`.
- Orquestación local: `docker-compose.yml` en la raíz.

## 2. Contexto obligatorio antes de trabajar

1. **Al iniciar la sesión, lee `docs/ENUNCIADO.md` completo.** Después, en cada tarea, relee las
   secciones del enunciado que la tarea cubre (la columna «Cubre» de `docs/PLAN.md`).
2. Lee la tarea en `docs/PLAN.md` antes de escribir código.
3. Todo cambio debe poder justificarse con un requisito del enunciado o una tarea del PLAN.
   Si algo no está en ninguno de los dos, **no lo hagas**: pregunta al usuario y sugiere consultarlo
   con el revisor (Jeancarlo, `@Jeancarlospp`).
4. Usa el grafo de graphify (sección 9) para orientarte en el código antes de buscar a ciegas.

## 3. Puerta de entorno (no se empieza sin esto)

Antes de la primera tarea de cada sesión ejecuta:

```bash
python scripts/verificar_entorno.py      # Windows: py -3.12 scripts/verificar_entorno.py
```

- Si termina con código distinto de 0, **no empieces ninguna tarea**. Muestra al usuario qué falta
  y los comandos de instalación que imprime el script (o usa la skill `verificar-entorno`).
- No intentes «rodear» una herramienta faltante (por ejemplo, saltarte pruebas porque no hay Node).

## 4. Flujo de una tarea

Una tarea del PLAN = una rama `feature/<id>-<nombre>` = un Pull Request hacia `dev`.

1. **Skill `iniciar-tarea`**: actualiza `dev`, crea la rama, carga contexto (enunciado + PLAN + grafo)
   y lista los criterios de aceptación **antes** de programar.
2. Implementa en commits pequeños (ver sección 7). Cada funcionalidad va con sus pruebas en el mismo commit.
3. **Skill `cerrar-tarea`**: ejecuta la puerta de calidad y la revisión de calidad, y entrega el título y la
   descripción del PR. El push y el PR (desde la web de GitHub) los hace la persona.

## 5. Definition of Done (regla dura)

**No se pasa a la siguiente tarea, ni se abre el PR, mientras `python scripts/check.py` no termine con
código 0.** Ese script ejecuta:

- lint y formato de cada servicio modificado (ruff para Python, eslint + prettier para JS/TS);
- las pruebas del servicio modificado (pytest / jest);
- detección de código duplicado (jscpd, umbral 3 %);
- sincronía de las skills entre `.agents/skills/` y `.claude/skills/`;
- `vulnminer` sobre los cambios: **0 hallazgos** (cuando el motor ya exista en `security/vulnminer/`).

Además:

- Se cumplen todos los criterios de aceptación de la tarea en `docs/PLAN.md`.
- Se ejecutó la revisión de calidad (`revision-calidad` en Codex; `/simplify` y `/code-review` en Claude Code)
  y se corrigió lo que encontró, volviendo a correr `check.py`.
- Si una prueba falla, se corrige el código. **Nunca** se borra, se salta (`skip`, `xit`, `--passWithNoTests`)
  ni se debilita una prueba para que pase.

Una tarea se marca ✅ en `docs/PLAN.md` solo cuando su PR está mergeado en `dev` con el CI en verde.

## 6. Reglas de calidad del código

- **Reutiliza antes de crear**: busca en el grafo (`graphify query`, `graphify def`) si ya existe algo
  equivalente. No dupliques lógica entre archivos ni entre servicios.
- Funciones cortas con una sola responsabilidad; evita anidamientos profundos.
- Nombres descriptivos y consistentes con el código vecino. Código y mensajes en español, salvo
  nombres impuestos por frameworks.
- Sin código muerto, sin `console.log`/`print` de depuración, sin comentarios que repiten el código.
  Comenta solo el *porqué* cuando no es obvio.
- Manejo de errores explícito: nada de `catch` vacíos ni `except: pass`.
- No agregues dependencias sin necesidad; si agregas una, justifícala en el PR y fija su versión.
- Respeta la estructura de carpetas acordada; no crees carpetas nuevas en la raíz sin que el PLAN lo indique.

## 7. Commits, ramas y Pull Requests (resumen; detalle en CONTRIBUTING.md)

- Rama: `feature/<id>-<nombre-corto>` creada **desde `dev` actualizado** (ej. `feature/t21-auth`).
- Commits con *Conventional Commits* en español:
  `tipo(scope): descripción en presente` → `feat(auth): agrega login con JWT`.
  Tipos: `feat`, `fix`, `test`, `refactor`, `docs`, `ci`, `chore`, `security`.
  Scopes: `auth`, `productos`, `pedidos`, `vulnminer`, `ci`, `telegram`, `docs`, `repo`, `ia`.
- Un cambio lógico por commit. Los commits listados en la tarea del PLAN son la guía.
- PR siempre hacia `dev` (salvo promociones `dev → test` y `test → main`), con la plantilla completa.
- Revisor: `@Jeancarlospp` en todos los PRs; los PRs de Jeancarlo los revisa `@josu4ss`.

## 8. Reglas de seguridad (el proyecto se evalúa por esto)

**Código de los microservicios**

- Nunca escribas secretos, tokens, contraseñas ni claves en el código. Usa variables de entorno y
  documenta cada una en `.env.example` con un valor de ejemplo falso.
- Consultas a base de datos siempre parametrizadas o mediante ORM; nunca concatenando entradas.
- Valida toda entrada (DTOs con class-validator, modelos Pydantic, esquemas en Express).
- Autenticación con JWT firmado con secreto de entorno y expiración corta; contraseñas con bcrypt.
- **Autorización en cada endpoint**: verificar rol y propiedad del recurso (evita BOLA / API1 y A01).
- Errores sin trazas internas hacia el cliente; cabeceras de seguridad (helmet o equivalente); CORS restringido.

**Pipeline (GitHub Actions)**

- Prohibido `pull_request_target` para ejecutar código del PR.
- `permissions:` mínimos en cada workflow (por defecto `contents: read`).
- Los secretos `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` solo se usan en el job de notificación, que no
  ejecuta código del PR. Nunca se imprimen en logs.
- El análisis se ejecuta con el motor de la rama base, no con el del PR.
- El fallo de Telegram no cambia el resultado del control de seguridad.

## 9. Prohibido para la IA

- `git push` o `git commit` directos a `dev`, `test` o `main`.
- Cualquier `git push` (también de ramas `feature/*`) y crear PRs con `gh pr create`: el push y el PR
  los hace la persona; el PR se crea desde la web de GitHub.
- Agregar `Co-Authored-By` u otra línea que atribuya un commit a la IA: los commits son solo del integrante.
- `git push --force`, `git commit --no-verify`, `git reset --hard` sobre trabajo de otros.
- Modificar `.github/`, `security/`, `scripts/`, `AGENTS.md`, `CLAUDE.md`, `.agents/` o `.claude/` si la
  tarea actual no lo indica explícitamente (estas rutas tienen dueños en `.github/CODEOWNERS`).
- Mergear PRs, aprobar PRs o cambiar la configuración de GitHub (rulesets, secretos): lo hace una persona.
- Desactivar, borrar o debilitar pruebas, reglas de lint o controles del pipeline.
- Inventar requisitos que no están en `docs/ENUNCIADO.md` o `docs/PLAN.md`.

## 10. graphify (contexto del código)

- En este equipo `graphify-out/` **no se versiona** (está en `.gitignore`): cada integrante genera su grafo.
  Si no existe, ejecuta `graphify update .` (usa el AST; no necesita API key).
- El git hook (`graphify hook install`) lo actualiza tras cada commit.
- Las reglas de uso están en la sección «graphify» de abajo, generada por la herramienta. No la edites a mano:
  se regenera con `graphify codex install --project`.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
