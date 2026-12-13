# Plan de trabajo — Proyecto Integrador Parcial II

> Plan maestro del equipo. Cada tarea indica **responsable, rama, dependencias, requisitos del
> enunciado que cubre, commits previstos, criterios de aceptación y pruebas**.
> Antes de empezar cualquier tarea lee [`AGENTS.md`](../AGENTS.md) y las secciones de
> [`ENUNCIADO.md`](ENUNCIADO.md) indicadas en «Cubre».
>
> **Regla dura:** una tarea solo se marca ✅ cuando su PR está mergeado en `dev`, con
> `python scripts/check.py` en 0 y el CI en verde. No se empieza una tarea cuyas dependencias no estén ✅.

**Equipo**

| Integrante | GitHub | Revisa los PRs de |
|---|---|---|
| Jeancarlo Santi | `@Jeancarlospp` | todos los integrantes |
| Josue Solano | `@josu4ss` | Jeancarlo |
| Alexander Toapanta | `@AlexanderToapanta` | — |

**Entrega:** 15/12/2026 en horario de clase.

---

## Resumen y estado

| ID | Tarea | Responsable | Depende de | Estado |
|---|---|---|---|---|
| F0 | Bootstrap del repositorio y configuración de GitHub | Jeancarlo | — | ✅ |
| T1.1 | Motor vulnminer incorporado al repo | Jeancarlo | F0 | ✅ |
| T1.2 | Códigos de salida 0 / 1 / 2 | Jeancarlo | T1.1 | ✅ |
| T1.3 | Modo diff (`--base`) | Jeancarlo | T1.2 | ✅ |
| T1.4 | Reporte JSON completo | Jeancarlo | T1.3 | ✅ |
| T1.5 | Política de bloqueo e integridad del modelo | Jeancarlo | T1.4 | ✅ |
| T2.0 | Estructura de servicios, contrato de API y docker-compose | Alexander | F0 | ✅ |
| T2.1 | Microservicio `auth` (NestJS) | Jeancarlo | T2.0 | ✅ |
| T2.2 | Microservicio `productos` (FastAPI) | Alexander | T2.0 | ✅ |
| T2.3 | Microservicio `pedidos` (Express) | Josue | T2.0 | ✅ |
| T2.4 | Pruebas funcionales y de integración entre servicios (e2e) | Alexander | T2.1, T2.2, T2.3 | ✅ |
| T3.1 | Workflow: validación de ramas | Josue | F0 | ✅ |
| T3.2 | Workflow: build y pruebas por etapa | Josue | T3.1, T2.0 | ✅ |
| T3.3 | Workflow: análisis con vulnminer y reportes | Jeancarlo | T1.5, T3.1 | ✅ |
| T3.4 | Notificaciones por Telegram | Jeancarlo | T3.3 | ✅ |
| T3.5 | Validación final hacia `main` y versión estable | Jeancarlo | T3.2, T3.3 | ✅ |
| T3.6 | Rulesets, checks obligatorios y CODEOWNERS activos | Alexander | T3.2, T3.3, T3.5 | ✅ |
| F4 | Escenarios E01–E12 con evidencias | Todos | F1, F2, F3 | ✅ 12 de 12 |
| F5 | README final, arquitectura, versión v1.0.0 y defensa | Todos | F4 | ✅ (el informe y la defensa se presentan fuera del repositorio) |

### Cronograma

| Fecha | Objetivo del día |
|---|---|
| Mar 09/12 | F0 completo. Todos con `verificar_entorno.py` en 0. |
| Mié 10/12 | T1.1–T1.3 · T2.0 · T3.1 |
| Jue 11/12 | T1.4–T1.5 · T2.1, T2.2, T2.3 en paralelo · T3.2 |
| Vie 12/12 | T2.4 · T3.3 · T3.4 · T3.5 |
| Sáb 13/12 | T3.6 · F4 (escenarios y evidencias) |
| Dom 14/12 | F5 · ensayo de la defensa (cada integrante ejecuta todos los escenarios) |
| Lun 15/12 | Entrega |

---

## Convenciones que aplican a todas las tareas

- **Rama:** `feature/<id>-<nombre>` creada desde `dev` actualizado (skill `iniciar-tarea`).
- **Commits:** `tipo(scope): descripción` en español (ver `CONTRIBUTING.md`). Los commits listados abajo
  son la guía; se pueden dividir más, nunca juntar cambios no relacionados.
- **PR:** hacia `dev`, título `[T<id>] ...`, plantilla completa, revisor según la tabla de equipo.
- **Pruebas:** cada funcionalidad con sus pruebas en el mismo commit. Estructura obligatoria por
  servicio (permite al pipeline ejecutar cada tipo por separado, Tabla 2 del enunciado):

  | Tipo | Node (`auth`, `pedidos`) | Python (`productos`) | Etapas que lo ejecutan |
  |---|---|---|---|
  | Unitarias | `test/unit/*.spec.(ts\|js)` → `npm run test:unit` | `tests/unit/` → `pytest tests/unit` | dev, test, main |
  | Integración | `test/integration/` → `npm run test:integration` | `tests/integration/` | dev, test, main |
  | API (endpoints) | `test/api/` → `npm run test:api` | `tests/api/` | test, main |
  | Autenticación y autorización | `test/auth/` → `npm run test:auth` | `tests/auth/` | test, main |
  | Funcionales e integración entre servicios | `tests/e2e/` en la raíz (con docker compose) | — | test, main |

  `npm test` / `pytest` sin argumentos ejecutan todo. Cada servicio Node define además
  `npm run lint` y `npm run format:check`; `productos` usa `ruff check` y `ruff format --check`.
- **Entornos de Python:** cada carpeta Python tiene su `.venv` con Python 3.12, que `scripts/check.py` usa automáticamente:

  ```bash
  uv venv --python 3.12 security/.venv
  uv pip install --python security/.venv -r security/requirements.txt
  uv venv --python 3.12 services/productos/.venv
  uv pip install --python services/productos/.venv -e "services/productos[dev]"
  ```

---

## F0 · Bootstrap del repositorio — Jeancarlo

**Cubre:** 4.1 (req. 2), 4.2 (ramas), 4.5.2 (secretos), entregable 6.
**Excepción documentada:** estos commits van **directo a `main`** porque las ramas protegidas aún no existen.
Como el hook `no-commit-to-branch` ya está activo, se usa `SKIP=no-commit-to-branch git commit ...` solo en F0.

**Commits (en `main`)**

1. `docs: agrega el enunciado completo del proyecto y el README inicial`
2. `chore(repo): agrega estándares del repositorio (gitignore, gitattributes, editorconfig, pre-commit, jscpd, ruff, graphifyignore)`
3. `docs(repo): agrega reglas para IAs, guía de contribución, entorno y plan de trabajo`
4. `chore(ia): agrega skills compartidas y hooks de graphify para Claude Code y Codex`
5. `chore(repo): agrega scripts de verificación de entorno y puerta de calidad`
6. `chore(repo): agrega plantilla de PR y CODEOWNERS`

**Configuración en GitHub (manual, en este orden)**

- [x] `git push origin main` con los commits anteriores.
- [x] Crear `dev` y `test` desde `main`: `git switch -c dev && git push -u origin dev`, luego lo mismo para `test`.
- [x] *Settings → General*: rama por defecto **`dev`**; en *Pull Requests* dejar solo **Allow merge commits**;
      activar **Automatically delete head branches**.
- [x] *Settings → Actions → General*: **Require approval for all external contributors**;
      *Workflow permissions* = **Read repository contents**; desmarcar **Allow GitHub Actions to create and approve pull requests**.
- [x] *Settings → Rules → Rulesets → New branch ruleset* `proteccion-ramas-principales`:
      Enforcement **Active**, bypass list **vacía**, objetivo `dev`, `test`, `main`; activar
      **Restrict deletions**, **Block force pushes**, **Require a pull request before merging** (0 aprobaciones por ahora).
      Los *status checks* obligatorios se agregan en T3.6.
- [x] Bot de Telegram: crearlo con @BotFather, crear un grupo con los 3 integrantes y el bot, obtener el `chat_id`
      con `https://api.telegram.org/bot<TOKEN>/getUpdates`, y en @BotFather aplicar `/setjoingroups` → Disable y `/setprivacy` → Enable.
- [x] *Settings → Secrets and variables → Actions*: `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`.

**Criterios de aceptación**

- `python scripts/verificar_entorno.py` en 0 en las máquinas de los 3 integrantes.
- `python scripts/check.py` en 0 (controles de servicios y vulnminer omitidos).
- Un `git push origin <feature>:dev` es rechazado por GitHub. Es la primera prueba de E11.

---

## F1 · Motor de análisis (vulnminer) — Jeancarlo

Origen: repositorio del Laboratorio 1 (`Jeancarlospp/Clasificador_vulnerabilidades`, commit `90597b2`).
Al repo solo se copia el **paquete de ejecución**: código y modelo entrenado. Los datos, notebooks y entrenamiento
se quedan en el repo del laboratorio.

### T1.1 · Motor vulnminer incorporado al repo

- **Rama:** `feature/t11-vulnminer-base`
- **Cubre:** 4.3 req. 3, 5 y 6 · 4.1 req. 3 · entregable 2.
- **Commits**
  1. `chore(vulnminer): incorpora el paquete de ejecución del modelo desde el Laboratorio 1`:
     copia `vulnminer/` (sin `__pycache__`) a `security/vulnminer/`, incluido `modelos/vulnminer.joblib` y `datos/`.
  2. `feat(vulnminer): permite ejecutar el motor con python -m vulnminer`: agrega `__main__.py`.
  3. `chore(vulnminer): fija dependencias y registra la huella SHA256 del modelo`:
     `security/requirements.txt` con versiones exactas (scikit-learn 1.9.1, numpy 2.5.5, scipy 1.18.1, pandas 3.1.1,
     joblib 1.6.0, pyyaml 6.0.3) y `security/vulnminer/modelos/vulnminer.joblib.sha256`.
  4. `test(vulnminer): agrega pruebas de humo del CLI con fragmentos limpio y vulnerable`:
     `security/tests/` y `security/tests/fixtures/`.
  5. `docs(vulnminer): documenta procedencia, uso e interfaz del motor`: `security/README.md`.
- **Criterios de aceptación**
  - `PYTHONPATH=security python -m vulnminer info` muestra el modelo y sus métricas.
  - `scan` sobre el fixture vulnerable reporta al menos un hallazgo con categoría OWASP; sobre el limpio, 0.
  - El modelo carga con las versiones fijadas (sin advertencias de versión de scikit-learn).
- **Pruebas:** `pytest security/tests`.

### T1.2 · Códigos de salida 0 / 1 / 2

- **Rama:** `feature/t12-codigos-salida`
- **Cubre:** 4.3 req. 8 y 9 · Tabla 1 · E08.
- **Commits**
  1. `feat(vulnminer): devuelve código 1 cuando hay hallazgos que incumplen la política`
  2. `feat(vulnminer): convierte cualquier error de ejecución en código 2 con mensaje claro`
     (modelo ausente o corrupto, ruta inválida, excepción interna).
  3. `test(vulnminer): cubre los tres códigos de salida`
- **Criterios:** limpio → 0; vulnerable → 1; modelo ausente, ruta inexistente o excepción forzada → 2, sin traceback crudo.

### T1.3 · Modo diff (`--base <ref>`)

- **Rama:** `feature/t13-modo-diff`
- **Cubre:** 4.3 req. 1, 2 y 4 · 4.4 actividad 6.
- **Commits**
  1. `feat(vulnminer): identifica archivos modificados con git diff contra una rama base`
     (`git diff --name-only --diff-filter=ACMR <base>...HEAD`, solo extensiones soportadas).
  2. `feat(vulnminer): analiza los archivos modificados completos con el contexto del proyecto`
     (el microservicio se deduce de la ruta `services/<nombre>/`).
  3. `test(vulnminer): prueba el modo diff con un repositorio git temporal`
  4. `chore(repo): usa el modo diff y los códigos de salida en scripts/check.py`
- **Criterios:** con `--base` solo aparecen hallazgos de archivos cambiados; sin archivos soportados → 0 con nota
  «sin cambios analizables»; ref inválida → 2.

### T1.4 · Reporte JSON completo

- **Rama:** `feature/t14-reporte-json`
- **Cubre:** 4.3 req. 7 y 10 · entregable 7 · 4.5.1 (datos que usará la notificación) · E08.
- **Commits**
  1. `feat(vulnminer): agrega commit, PR, ramas y resultado general al reporte JSON`
     (incluye el reporte mínimo con `resultado_general: ERROR` cuando el análisis falla).
  2. `feat(vulnminer): agrega la categoría principal de cada hallazgo y el resumen completo`
     (por microservicio, categoría y severidad, con todos los microservicios analizados y todas las severidades).
  3. `docs(vulnminer): publica el esquema del reporte en security/esquema-reporte.json`
  4. `test(vulnminer): valida el reporte contra el esquema`
- **Campos mínimos de cada hallazgo:** `microservicio`, `archivo`, `linea`, `categoria` (OWASP 2025 / API 2023),
  `severidad`, `descripcion`, `confianza`, `recomendacion`.
- **Campos globales:** `commit`, `pull_request`, `rama_origen`, `rama_destino`, `resultado_general`
  (`APROBADO` | `RECHAZADO` | `ERROR`), `politica`, `total_hallazgos`, `resumen`.
- **Decisiones (acordadas al iniciar la tarea)**
  - **Origen del commit, PR y ramas.** En un `pull_request`, `GITHUB_SHA` es un commit de merge temporal que nadie
    reconoce. Por eso se leen del evento del PR (archivo de `GITHUB_EVENT_PATH`): `pull_request.head.sha`,
    `number`, `head.ref` y `base.ref`. Fuera de GitHub Actions: `git rev-parse HEAD`, la rama actual y la
    referencia de `--base`. El pipeline no necesita configurar nada adicional.
  - **Reporte también ante error.** Si el análisis falla (código 2), se escribe igualmente `analisis.json` con
    `resultado_general: ERROR`, el mensaje de error y los datos del commit y del PR: es la evidencia de E08.
  - **`categoria` de cada hallazgo.** Es la categoría principal (mayor probabilidad entre OWASP Top 10:2025 y
    API Security Top 10:2023) con código y nombre. Si el modelo no asignó ninguna, la categoría es
    «pendiente de revisión». Se conservan las listas completas `owasp_top10` y `owasp_api`.
  - **Dependencia de pruebas.** `jsonschema` (versión fijada) solo en `security/requirements-dev.txt`.
- **Criterios:** el reporte de un análisis limpio, uno con hallazgos, uno en modo diff y uno con error cumplen el
  esquema; `resultado_general` coincide con el código de salida (0 → `APROBADO`, 1 → `RECHAZADO`, 2 → `ERROR`).

### T1.5 · Política de bloqueo e integridad del modelo

- **Rama:** `feature/t15-politica-integridad`
- **Cubre:** 4.3 req. 8 y 9 · 4.2 política 9 · E08.
- **Commits**
  1. `feat(vulnminer): agrega --fail-on con política por defecto cualquiera`
     (`cualquiera` | `baja` | `media` | `alta` | `critica`).
  2. `security(vulnminer): verifica la huella SHA256 del modelo antes de cargarlo`: si no coincide → código 2,
     «modelo alterado».
  3. `test(vulnminer): cubre política de bloqueo y modelo alterado`
- **Decisiones (acordadas al iniciar la tarea)**
  - **Hallazgos bloqueantes.** Cada hallazgo lleva `bloqueante` (su severidad alcanza la de `--fail-on`) y el reporte
    `hallazgos_bloqueantes`. El resultado es `RECHAZADO` (código 1) solo si hay al menos un hallazgo bloqueante;
    `total_hallazgos` sigue contando todos. Es la decisión «¿Hallazgos bloqueantes?» de la Figura 5.
  - **Huella obligatoria.** Todo modelo se verifica contra el `.sha256` que está a su lado **antes** de deserializarlo
    (joblib usa pickle, que puede ejecutar código): sin huella → código 2 «sin huella registrada»; huella distinta →
    código 2 «modelo alterado».
  - `scripts/check.py` pasa `--fail-on cualquiera` de forma explícita, igual que el pipeline.
  - La huella no impide que un PR cambie a la vez el modelo y su `.sha256`; eso lo cubren T3.3 (el pipeline ejecuta
    el motor de la rama base) y CODEOWNERS (política 9).
- **Criterios:** con `--fail-on alta`, un hallazgo de severidad Media no bloquea (código 0) y uno Alta o Crítica sí
  (código 1); un modelo con un byte cambiado o sin `.sha256` → código 2 sin cargarlo.
- **Interfaz final que usarán `scripts/check.py` y el pipeline** (se ejecuta desde `security/`; el objetivo es
  siempre el proyecto de microservicios, nunca el propio motor):
  `python -m vulnminer scan ../services --base <ref> --fail-on cualquiera --output ../reportes -q`

---

## F2 · Microservicios

Persistencia: **SQLite por servicio** (archivo en volumen en docker, base en memoria en las pruebas).
Comunicación: HTTP/JSON con JWT. El secreto compartido `JWT_SECRET` viene del entorno.

### T2.0 · Estructura de servicios, contrato de API y docker-compose — Alexander

- **Rama:** `feature/t20-estructura-servicios`
- **Cubre:** 4.1 req. 1 y 6 · 5.4 (comunicación entre microservicios).
- **Commits**
  1. `docs(repo): define el contrato de API y del JWT entre microservicios`: `docs/API.md` con endpoints,
     cuerpos, códigos de respuesta y claims del JWT (`sub`, `email`, `rol` ∈ {`admin`, `cliente`}, `exp`).
  2. `chore(repo): crea la estructura services/auth, services/productos y services/pedidos`:
     README de cada servicio y puertos (auth 3001, productos 8000, pedidos 3002).
  3. `chore(repo): agrega docker-compose y .env.example con las variables de los tres servicios`
- **Contrato mínimo (detallado en `docs/API.md`)**
  - `auth`: `POST /auth/registro`, `POST /auth/login` → `{ access_token }`, `GET /auth/perfil`, `GET /health`.
    El admin inicial se crea desde `ADMIN_EMAIL` y `ADMIN_PASSWORD`.
  - `productos`: `GET /productos`, `GET /productos/{id}`, `POST/PUT/DELETE /productos` (solo admin),
    `POST /productos/{id}/reservar` (cliente autenticado, valida stock), `GET /health`.
  - `pedidos`: `POST /pedidos` (cliente; consulta y reserva en `productos` con el token del usuario),
    `GET /pedidos` (solo los propios; admin ve todos), `GET /pedidos/{id}` (dueño o admin → evita BOLA), `GET /health`.
- **Decisiones (acordadas por el equipo y aprobadas por Jeancarlo al iniciar la tarea)**
  - **JWT:** HS256 firmado con `JWT_SECRET`, compartido por los tres servicios; claims `sub` (id del usuario),
    `email`, `rol` (`admin` | `cliente`) y `exp`; expiración de 15 minutos.
  - **Registro:** siempre crea un `cliente`; un `rol` enviado en el cuerpo se ignora (nadie se registra como admin).
    El admin inicial se crea desde `ADMIN_EMAIL` y `ADMIN_PASSWORD`.
  - **Pedidos de un solo producto:** `POST /pedidos {producto_id, cantidad}`. Con varios productos habría que deshacer
    reservas entre servicios si una falla, una complejidad que el enunciado no pide.
  - **Reserva:** `POST /productos/{id}/reservar {cantidad}` → 200 con el stock restante, 404 si el producto no
    existe, 409 si no hay stock suficiente.
  - **BOLA:** un pedido de otro usuario responde **404** (no se revela que existe).
  - **Errores:** el contrato garantiza los códigos de estado (400, 401, 403, 404, 409); el cuerpo usa el formato del
    framework, nunca con trazas internas.
  - **Comunicación:** auth 3001, productos 8000, pedidos 3002; `pedidos` llama a `productos` en `PRODUCTOS_URL`
    reenviando el token del usuario.
  - **Secretos en compose:** sin valores por defecto. La configuración se valida con
    `docker compose --env-file .env.example config`; para levantar los servicios cada integrante crea su `.env`
    local a partir de `.env.example` con secretos propios.
- **Criterios:** contrato revisado y aprobado por Jeancarlo antes de que empiecen T2.1–T2.3;
  `docker compose --env-file .env.example config` válido.

### T2.1 · Microservicio `auth` (NestJS / TypeScript) — Jeancarlo

- **Rama:** `feature/t21-auth`
- **Cubre:** 4.1 req. 1 · Tabla 2 (unitarias, API, autenticación y autorización).
- **Commits**
  1. `chore(auth): inicializa el proyecto NestJS con lint, formato y jest`
     (scripts `lint`, `format:check`, `test`, `test:unit`, `test:integration`, `test:api`, `test:auth`).
  2. `feat(auth): agrega registro de usuarios con contraseña cifrada con bcrypt`
     (incluye ValidationPipe con whitelist: el registro lo necesita para validar y descartar `rol`).
  3. `feat(auth): agrega login que emite JWT firmado con secreto de entorno`
  4. `feat(auth): agrega guardas de JWT y de roles y el endpoint de perfil`
  5. `security(auth): agrega helmet y límite de peticiones en login y registro`
  6. `feat(auth): crea el admin inicial desde variables de entorno`
  7. `chore(auth): agrega Dockerfile con usuario sin privilegios` (el healthcheck quedó en
     `docker-compose.yml` desde T2.0).
- **Pruebas:** unitarias del servicio de usuarios y del JWT; API (registro, login y perfil con supertest);
  auth (sin token → 401, token inválido o expirado → 401, rol insuficiente → 403).
- **Criterios:** vulnminer con 0 hallazgos sobre `services/auth`; ninguna contraseña ni secreto en logs ni respuestas;
  el servicio no arranca si falta `JWT_SECRET` o tiene menos de 32 caracteres (ni si falta otra variable obligatoria) y lo indica con un mensaje claro.

### T2.2 · Microservicio `productos` (FastAPI / Python) — Alexander

- **Rama:** `feature/t22-productos`
- **Cubre:** 4.1 req. 1 · Tabla 2.
- **Commits**
  1. `chore(productos): inicializa el proyecto FastAPI con ruff y pytest` (`pyproject.toml`).
  2. `feat(productos): agrega el modelo y repositorio de productos con SQLAlchemy`
  3. `feat(productos): agrega endpoints de consulta de productos`
  4. `feat(productos): agrega validación de JWT y autorización por rol en escritura`
  5. `feat(productos): agrega CRUD de administración y reserva de stock`
  6. `chore(productos): agrega Dockerfile con usuario sin privilegios` (dependencias con versión exacta en
     `requirements.txt`; el healthcheck quedó en `docker-compose.yml` desde T2.0).
- **Pruebas:** unitarias (repositorio y reglas de stock); API (CRUD y reserva); auth (401 sin token, 403 para un
  cliente que intenta crear o borrar).
- **Criterios:** validación con Pydantic en todas las entradas; vulnminer con 0 hallazgos; el servicio no arranca si falta `JWT_SECRET` o tiene menos de 32 caracteres (ni si falta otra variable obligatoria) y lo indica con un mensaje claro.

### T2.3 · Microservicio `pedidos` (Express / JavaScript) — Josue

- **Rama:** `feature/t23-pedidos`
- **Cubre:** 4.1 req. 1 y 6 · Tabla 2 · 5.4 (comunicación entre microservicios).
- **Commits**
  1. `chore(pedidos): inicializa el proyecto Express con eslint, prettier y jest`
  2. `feat(pedidos): agrega middleware de JWT y de roles`
  3. `feat(pedidos): agrega el cliente HTTP hacia productos con el token del usuario`
  4. `feat(pedidos): agrega creación de pedidos con reserva de stock`
  5. `feat(pedidos): agrega consulta de pedidos restringida al dueño o admin`
  6. `security(pedidos): agrega helmet, validación de entradas y manejo de errores sin trazas`
  7. `chore(pedidos): agrega Dockerfile y healthcheck`
- **Pruebas:** unitarias (cálculo del pedido); integración (cliente de `productos` simulado con nock: éxito,
  sin stock, servicio caído); API; auth (401, 403 y **BOLA**: un cliente no puede ver el pedido de otro → 403 o 404).
- **Criterios:** vulnminer con 0 hallazgos; el servicio no arranca si falta `JWT_SECRET` o tiene menos de 32 caracteres (ni si falta otra variable obligatoria) y lo indica con un mensaje claro.

### T2.4 · Pruebas funcionales y de integración entre servicios — Alexander

- **Rama:** `feature/t24-e2e`
- **Cubre:** 5.4 y 5.5 (funcionales e integración entre microservicios) · Tabla 2.
- **Commits**
  1. `test(repo): agrega el entorno e2e con docker compose y espera de salud de los servicios`
  2. `test(repo): agrega el flujo funcional registro, login, compra y consulta de pedidos`
  3. `test(repo): agrega pruebas de autorización entre servicios (token ajeno, rol incorrecto)`
- **Ubicación:** `tests/e2e/` (pytest + httpx) y `scripts/e2e.py` (levanta compose, ejecuta y baja).
- **Criterios:** `python scripts/e2e.py` en 0 en Linux y Windows; el script genera un `.env` temporal con secretos
  aleatorios y termina con `docker compose down -v` (ver `docs/API.md`, sección 6). Antes de levantar compose
  comprueba que los puertos 3001, 8000 y 3002 estén libres; si no, sale con 2 y lo indica.

---

## F3 · Pipeline DevSecOps (GitHub Actions)

Archivo principal: `.github/workflows/pipeline.yml`, disparado con `pull_request` (tipos `opened`, `synchronize`,
`reopened`, `edited`) hacia `dev`, `test` y `main`. `synchronize` cumple la política 8 (re-ejecución con nuevos commits).

### T3.1 · Validación de ramas — Josue

- **Rama:** `feature/t31-validar-ramas`
- **Cubre:** 4.2 políticas 4 y 5 · 4.4 actividades 1 y 2 · E03, E04, E05.
- **Commits**
  1. `feat(ci): agrega script que valida la combinación de ramas origen y destino`: `scripts/validar_ramas.py`.
     Permitido: `feature/*→dev`, `dev→test`, `test→main`. Todo lo demás falla con un mensaje claro.
  2. `test(ci): cubre todas las combinaciones permitidas y bloqueadas`: `tests/scripts/test_validar_ramas.py`.
  3. `ci(ci): agrega el workflow pipeline con el job validar-ramas`
- **Criterios:** un PR `feature→test` falla en `validar-ramas` y los demás jobs no se ejecutan.

### T3.2 · Build y pruebas por etapa — Josue

- **Rama:** `feature/t32-build-pruebas`
- **Cubre:** Tabla 2 · 4.4 actividades 3, 4, 5, 9 y 13 · 5.4 · 5.5 · E09.
- **Commits**
  1. `ci(ci): agrega build de los tres servicios con matriz Node y Python y caché de dependencias`
  2. `ci(ci): ejecuta unitarias e integración en PR hacia dev`
  3. `ci(ci): agrega funcionales, API, autenticación y e2e en PR hacia test y main`
  4. `ci(ci): ejecuta las pruebas de security/ y scripts/`
- **Criterios:** una prueba rota en un PR hace fallar el job y bloquea el merge (E09); los jobs de prueba no
  tienen acceso a secretos.
- **Jobs por rama destino** (resumen de las condiciones `if:` de `pipeline.yml`, que es la fuente de verdad; T3.5 lo
  usa para distinguir un job omitido a propósito de uno omitido indebidamente):

  | Job (`pipeline.yml`) | PR → `dev` | PR → `test` / `main` |
  |---|:---:|:---:|
  | `validar-ramas` | ejecuta | ejecuta |
  | `build-pruebas` (matriz `auth`, `pedidos`, `productos`): build, unitarias e integración | ejecuta | ejecuta |
  | `build-pruebas`: pasos de API y autenticación | pasos omitidos | ejecuta |
  | `e2e` (`scripts/e2e.py` con Docker Compose) | omitido | ejecuta |
  | `pruebas-herramientas` (`security/tests` y `tests/scripts`) | ejecuta | ejecuta |
  | `analisis-vulnminer` (T3.3) | ejecuta (cambios del PR) | ejecuta (cambios hacia `test`; proyecto completo hacia `main`) |
  | `validacion-final` (T3.5) | omitido | solo hacia `main`, si las pruebas y el análisis pasaron |
  | `control-seguridad` (T3.5) | siempre | siempre |
  | `notificar-telegram` (T3.4) | solo si el análisis bloquea | solo si el análisis bloquea |

  Si `validar-ramas` falla, los demás quedan omitidos y `control-seguridad` bloquea el merge.

### F3 · Endurecimiento del pipeline (acordado con Jeancarlo el 11/12, después de revisar T3.1 y T3.2)

- **Rama:** `feature/f3-endurecimiento-pipeline` · revisor `josu4ss`.
- **Commits**
  1. `security(ci): ejecuta el validador de ramas desde dev y no desde el PR`: un PR que modifique
     `scripts/validar_ramas.py` no puede aprobarse a sí mismo (`ref: dev` en el checkout de `validar-ramas`; no la
     rama destino, porque `test` y `main` no tienen el script hasta la primera promoción).
     Editar el propio workflow sigue siendo posible en un PR; eso lo frena la revisión de CODEOWNERS (T3.6).
  2. `ci(ci): cancela ejecuciones obsoletas del mismo PR y limita la duración de cada job`: `concurrency` por número
     de PR (editar el título o la descripción no cancela la ejecución en curso) y `timeout-minutes` en cada job.
  3. `docs(repo): ...`: T3.2 ✅, tabla de jobs por etapa y regla de merge en `CONTRIBUTING.md`.
- **Verificación en GitHub** (PRs cerrados sin mergear):
  - ✅ un PR `dev → test` ejecuta API, autenticación y `e2e` en Actions (PR #17: 6 checks en verde, e2e 7 de 7);
  - ✅ un PR `feature/... → test` hace fallar `validar-ramas` y omite el resto (PR #18).

### T3.3 · Análisis con vulnminer y reportes — Jeancarlo

- **Rama:** `feature/t33-analisis-vulnminer`
- **Cubre:** 4.3 req. 1–10 · 4.4 actividades 6, 7, 8, 10 y 13 · E02, E08, E10.
- **Commits**
  1. `ci(vulnminer): agrega el job de análisis con permisos de solo lectura`
     (`fetch-depth: 0`; Python 3.12 con caché; `--base origin/<rama destino>`).
  2. `security(ci): ejecuta siempre el motor de la rama base y verifica el modelo del PR contra su huella`
     **Cambio respecto al plan (11/12):** el plan usaba el motor del PR cuando el PR modificaba `security/`, pero
     eso contradice `AGENTS.md` («el análisis se ejecuta con el motor de la rama base, no con el del PR»): un PR podía
     alterar el modelo y también su huella, o el código del motor, y aprobarse a sí mismo. Ahora el código, las
     dependencias y la huella SHA256 salen siempre de la rama base (o de `dev` si la base aún no tiene `security/`),
     extraídos con `git archive` a `$RUNNER_TEMP`, fuera del workspace del PR. El modelo es el del PR y se verifica
     contra esa huella antes de cargarlo: E08 se demuestra igual (código 2) aunque el PR cambie la huella.
  3. `ci(vulnminer): publica el reporte JSON como artefacto con retención de 30 días`
     (`reporte-vulnminer-pr<N>-intento<M>`, con JSON y HTML, escritos en `$RUNNER_TEMP` para que el PR no pueda
     colocar un reporte falso; se publica también si hay hallazgos o error).
  4. `ci(vulnminer): expone el código de salida y el resumen en el Job Summary`
     (`scripts/resumen_analisis.py`, sin fragmentos de código y tomado de la rama destino o de `dev`, no del PR; el job
     expone la salida `codigo` para T3.4 y T3.5). Si el PR borra el modelo, el motor lo informa con código 2.
- **Criterios:** hallazgos → job en rojo y reporte descargable; modelo alterado → código 2 y bloqueo; sin hallazgos → verde.
- **Alcance:** se analiza `services/` (los microservicios), igual que `scripts/check.py`.
- **Verificado en local** (ejecutando los bloques `run:` del job con `bash -eo pipefail`): PR sin cambios en `services/`
  → 0; PR con SQL concatenado en `pedidos` → 1 (A05:2025, Crítica); PR que altera `vulnminer.joblib` → 2 («modelo
  alterado»), también si el PR actualiza la huella; `dev → test` (sin `security/` en `test`) → motor de `dev`, analiza
  los tres servicios completos y aprueba.

### T3.4 · Notificaciones por Telegram — Jeancarlo

- **Rama:** `feature/t34-telegram`
- **Cubre:** 4.5 completo (campos, 4.5.1 y 4.5.2) · 4.4 actividad 11 · E02, E12.
- **Commits**
  1. `feat(telegram): agrega el generador del mensaje con los diez campos obligatorios`:
     `scripts/notificar_telegram.py` lee el reporte y el contexto del PR; sin fragmentos de código.
  2. `feat(telegram): envía el mensaje por HTTPS con tiempo límite y registra errores sin exponer el token`
     (siempre termina en 0, de modo que el fallo de Telegram no cambia el resultado).
  3. `test(telegram): cubre el formato del mensaje y los errores de envío`
  4. `ci(telegram): agrega el job notificar separado, con secretos y sin ejecutar código del PR`
     (`if: always()` cuando el análisis falla; descarga el artefacto; `continue-on-error: true`).
- **Criterios:** el mensaje se parece a la Figura 9 del enunciado; con `TELEGRAM_CHAT_ID` inválido el job registra el
  error y el merge sigue bloqueado (E12).
- **Diseño:** el job `notificar-telegram` depende de `analisis-vulnminer` y se ejecuta solo cuando este falla (código 1
  o 2, o si el job se cae antes del análisis); no avisa si vulnminer aprobó y falló un paso posterior, ni al editar
  solo el título o la descripción del PR (mismo commit, ya notificado). El script sale de `dev` como el validador (nunca del PR) y los secretos
  existen solo en el paso que envía. El mensaje no lleva fragmentos de código, rutas de archivos ni recomendaciones, y
  escapa el HTML de los datos que controla el autor del PR (ramas, nombres). Un fallo de Telegram queda como
  `::warning::` sin el token y el script termina en 0; el job además tiene `continue-on-error`. El bloqueo lo marca
  `analisis-vulnminer`, así que no depende del envío (Figura 8).
- **Verificado en local:** vulnminer real sobre un PR con SQL concatenado en `pedidos` → código 1 y mensaje con los diez
  campos (solo `pedidos` como microservicio afectado); envío con un token falso a la API real → `HTTP 401: Unauthorized`
  registrado sin el token y salida 0; sin secretos → aviso y salida 0.

### T3.5 · Validación final hacia `main` y versión estable — Jeancarlo

- **Rama:** `feature/t35-validacion-final`
- **Cubre:** 5.6 · Tabla 2 (validación final de seguridad) · Figura 7 (procedencia y artefactos).
- **Commits**
  1. `ci(ci): agrega el job control-seguridad que agrega el resultado de todos los controles`
     (único check obligatorio; falla si algún job falló o fue omitido indebidamente).
  2. `security(ci): agrega la validación final hacia main`: origen exclusivamente `test`, análisis completo del
     repositorio (sin diff), verificación de la huella del modelo y del resultado de las pruebas.
  3. `ci(ci): registra la versión estable con tag y release al integrar en main`: `.github/workflows/release.yml`.
- **Criterios:** un PR `test→main` en verde habilita el merge y, al integrarse, crea la release.
- **Diseño:**
  - `control-seguridad` (`scripts/control_seguridad.py`) recibe `toJSON(needs)` y exige `success` en cada control;
    solo acepta un job omitido cuando no corresponde a la rama destino (`e2e` hacia `dev`; `validacion-final` hacia
    `dev` y `test`). Un job omitido cuenta como exitoso para GitHub, por eso el ruleset exige este job y no cada uno.
    El script sale de `dev` (solo este PR usa el suyo, porque `dev` aún no lo tiene).
  - Hacia `main`, `analisis-vulnminer` analiza el proyecto completo (sin `--base`).
  - `validacion-final` (`scripts/validacion_final.py`, scripts de `dev` y huella de `main` o `dev`) verifica:
    procedencia (`test` del mismo repositorio y en su último commit), pruebas, reporte del análisis completo
    (APROBADO, política `cualquiera`, mismo commit), huella SHA256 del modelo y las políticas de `dev`, `test` y
    `main` (API `rules/branches`: PR con aprobación y CODEOWNERS, checks `validar-ramas` y `control-seguridad`, sin
    borrado ni force push). Hasta que T3.6 active los checks obligatorios, un PR `test→main` queda bloqueado.
  - Ambos workflows usan `shell: bash` (`-eo pipefail`): sin shell explícito, un control que falla antes de `| tee`
    dejaría el paso en verde.
  - `release.yml` (al integrar en `main`) calcula la versión con `scripts/version_estable.py` (v1.0.0 y luego sube el
    parche) y publica la release con la huella del modelo; es el único job con `contents: write`.
- **Verificado en local** (bloques `run:` del workflow con `bash -eo pipefail`, repositorio con `dev`, `test` y
  `main`): análisis completo hacia `main` → APROBADO en 43 archivos; validación final con las reglas reales → bloquea
  por los checks de T3.6 y, con ellos, aprueba; e2e fallido, `test` desactualizado y modelo alterado → bloquea; un PR
  que reemplaza los scripts de validación o de control no cambia el resultado; versión v1.0.0 → v1.0.1 y no repite
  la etiqueta al re-ejecutar.

### T3.6 · Rulesets, checks obligatorios y CODEOWNERS — Alexander

- **Rama:** `feature/t36-politicas-ramas`
- **Cubre:** 4.2 políticas 1–9 · entregable 4 · E11.
- **Configuración en GitHub** (ya activa; Jeancarlo verifica)
  - Ruleset: *Require status checks* → `validar-ramas` y `control-seguridad`; *Require a pull request* con
    **1 aprobación**, **Require review from Code Owners** y **Dismiss stale approvals**; bypass list vacía.
- **Commits**
  1. `docs(repo): documenta la política de ramas y protección en docs/RAMAS.md`
  2. `docs(repo): exporta la configuración del ruleset a docs/rulesets/`
     (`gh api repos/{owner}/{repo}/rulesets/<id>` → JSON).
  3. `security(ci): quita el respaldo que usa el control-seguridad del PR` (el paso «Descargar el control del PR
     mientras dev no lo tenga» solo hacía falta hasta que T3.5 llegara a `dev`).
- **Criterios:** push directo a `dev`, `test` o `main` es rechazado; no se puede mergear sin checks en verde ni sin
  aprobación de un code owner.

---

## F4 · Escenarios E01–E12 y evidencias

Cada escenario se ejecuta de verdad (PR o acción real) y se documenta en `docs/evidencias/EXX.md` con: enlace
al PR o al run, captura del resultado, artefacto o reporte, y captura de Telegram si aplica.

| ID | Escenario | Cómo se provoca | Resultado esperado | Responsable |
|---|---|---|---|---|
| E01 | feature → dev sin hallazgos | PR de una mejora limpia | checks verdes, merge habilitado | Alexander |
| E02 | feature → dev con vulnerabilidad | PR `feature/e02-demo-sqli` con SQL concatenado en `productos` | merge bloqueado y Telegram | Jeancarlo |
| E03 | feature → test | PR de una feature con base `test` | `validar-ramas` falla | Josue |
| E04 | feature → main | PR de una feature con base `main` | `validar-ramas` falla | Josue |
| E05 | dev → main | PR `dev` con base `main` | `validar-ramas` falla | Josue |
| E06 | dev → test con controles OK | PR de promoción | promoción habilitada | Alexander |
| E07 | test → main con controles OK | PR de promoción | integración final y release | Alexander |
| E08 | fallo del modelo | PR que altera `vulnminer.joblib` | código 2, bloqueo preventivo | Jeancarlo |
| E09 | fallo de pruebas | PR con una prueba que falla | integración bloqueada | Alexander |
| E10 | corrección y nuevo commit | commit que corrige E02 en el mismo PR | pipeline re-ejecutado y verde | Jeancarlo |
| E11 | push directo a rama protegida | `git push origin <feature>:dev` | rechazado por GitHub | Josue |
| E12 | fallo de Telegram | `TELEGRAM_CHAT_ID` inválido temporalmente y luego restaurado | error registrado, bloqueo intacto | Jeancarlo |

Los PRs de demostración de E02, E03, E04, E05, E08 y E09 **se cierran sin mergear** después de capturar la evidencia.

**Orden acordado:** E11 y E03–E05 primero; luego E01, E02 → E10, E08, E09 y E12; **E06 y E07 al final, junto con F5**,
porque cada integración en `main` crea una release y una sola promoción final deja la versión estable como `v1.0.0`.
Plantilla y convenciones de capturas en `docs/evidencias/README.md`.

**Avance (12/12):** los doce escenarios están ejecutados y documentados en `docs/evidencias/`. E06 y E07 se
ejecutaron con la promoción final de F5.

---

## F5 · Cierre

| Entregable | Archivo | Responsable |
|---|---|---|
| README final (instalación, configuración y ejecución) | `README.md` | Josue |
| Diagrama de arquitectura (Mermaid) | `docs/ARQUITECTURA.md` | Alexander |
| Índice de evidencias | `docs/evidencias/README.md` | Alexander |
| Promoción final dev → test → main y release `v1.0.0` | — | Jeancarlo |
| Informe final en PDF (LaTeX) con los entregables 1–9 y los escenarios E01–E12, reutilizando las capturas de `docs/evidencias/img/` (acordado el 12/12) | Se entrega aparte, fuera del repositorio | Todos |

Commits: `docs(repo): ...` en ramas `feature/f5-<entregable>`.

**Avance (12/12):** README final y `docs/ARQUITECTURA.md` integrados (PR #33). La promoción dev → test (PR #34) y
test → main (PR #35) ejecutó E06 y E07, y `release.yml` registró la versión estable `v1.0.0`.

---

## Cobertura del enunciado

| Requisito (ver anexo de ENUNCIADO.md) | Tareas |
|---|---|
| Ramas protegidas, solo PR, sin push directo (4.2 · 1, 2) | F0, T3.6 |
| Controles obligatorios como required checks (4.2 · 3, 7) | T3.5, T3.6 |
| Validación origen/destino y no omitir etapas (4.2 · 4, 5) | T3.1 |
| Nadie omite controles (4.2 · 6) | F0 (bypass vacío), T3.6 |
| Re-ejecución con nuevos commits (4.2 · 8) | T3.1 (`synchronize`), E10 |
| Protección del pipeline y del modelo (4.2 · 9) | F0 (CODEOWNERS), T1.5, T3.3, T3.6 |
| git diff, CLI, contexto, SEMMA, OWASP (4.3 · 1–6) | T1.1, T1.3 |
| Reporte JSON (4.3 · 7) | T1.4 |
| Códigos de salida y bloqueo por error (4.3 · 8, 9; Tabla 1) | T1.2, T1.5 |
| Reportes como evidencia y artefactos (4.3 · 10; 4.4 · 10) | T3.3 |
| Actividades 1–13 del workflow (4.4) | T3.1–T3.5 |
| Controles por etapa (Tabla 2) | T3.2, T3.5 |
| Telegram: campos, seguridad, fallo independiente (4.5) | T3.4 |
| Proyecto de microservicios con pruebas | T2.0–T2.4 |
| Escenarios E01–E12 (4.6) | F4 |
| Entregables 1–9 (6) | F0–F5 |
