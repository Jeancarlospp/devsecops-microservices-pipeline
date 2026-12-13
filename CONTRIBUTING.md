# Guía de contribución

Aplica a todos los integrantes y a sus asistentes de IA. Las reglas para las IAs están en
[`AGENTS.md`](AGENTS.md); el plan de tareas, en [`docs/PLAN.md`](docs/PLAN.md).

## 1. Flujo de ramas (Figura 3 del enunciado)

```
feature/*  ──PR──▶  dev  ──PR──▶  test  ──PR──▶  main
```

| Rama | Propósito | Protegida |
|---|---|---|
| `feature/<id>-<nombre>` | Una tarea del PLAN. Se crea desde `dev` actualizado. | No (temporal) |
| `dev` | Integración de las features. | Sí |
| `test` | Validación: pruebas funcionales, de API, de autenticación y seguridad. | Sí |
| `main` | Versión estable. | Sí |

- Únicas integraciones permitidas: `feature/* → dev`, `dev → test`, `test → main`.
- Bloqueadas: `feature/* → test`, `feature/* → main`, `dev → main` y cualquier otra combinación.
- Nadie hace push directo a `dev`, `test` o `main`, ni siquiera el administrador.
- Los errores que se encuentren en `test` se corrigen con una nueva `feature/*` hacia `dev`.

## 2. Trabajar una tarea

```bash
git switch dev
git pull --ff-only origin dev
git switch -c feature/t22-productos      # nombre exacto en docs/PLAN.md

# ... commits ...

python scripts/check.py                  # debe terminar en 0 (Windows: py -3.12 scripts/check.py)
git push -u origin HEAD                  # el push lo haces tú, no la IA
```

El PR se crea desde la web de GitHub (botón **Compare & pull request**): base `dev`, plantilla completa
y revisor `Jeancarlospp` (o `josu4ss` si el autor es Jeancarlo). Los commits no llevan `Co-Authored-By`
de la IA.

Si `dev` avanzó mientras trabajabas, actualiza **tu** rama, nunca la protegida:

```bash
git fetch origin
git rebase origin/dev          # resuelve conflictos, luego: git push --force-with-lease (solo en tu feature)
```

## 3. Commits

Formato *Conventional Commits* en español, en presente y sin punto final:

```
tipo(scope): descripción breve

Cuerpo opcional: qué y por qué (no el cómo).
Refs: T2.2
```

| Tipo | Uso |
|---|---|
| `feat` | Funcionalidad nueva |
| `fix` | Corrección de un error |
| `test` | Pruebas nuevas o corregidas |
| `refactor` | Cambio interno sin cambiar el comportamiento |
| `security` | Endurecimiento o corrección de seguridad |
| `ci` | Workflows de GitHub Actions |
| `docs` | Documentación |
| `chore` | Configuración, dependencias, estructura |

Scopes: `auth`, `productos`, `pedidos`, `vulnminer`, `ci`, `telegram`, `docs`, `repo`, `ia`.

Reglas:

- Un cambio lógico por commit. La funcionalidad y sus pruebas van en el mismo commit.
- Nada de commits «wip», «arreglos» o «cambios». Ordena tu rama antes de abrir el PR.
- Nunca `--no-verify`. Si un hook falla, corrige la causa.

## 4. Pull Requests

- Título: `[T<id>] Descripción corta`, por ejemplo `[T2.2] Servicio productos con CRUD protegido por rol`.
- Cuerpo: la plantilla completa (`.github/pull_request_template.md`), con la salida de `scripts/check.py`.
- Revisor: `@Jeancarlospp` en todos los PRs; los PRs de Jeancarlo los revisa `@josu4ss`.
- Se mergea solo con el CI en verde y la aprobación del revisor **registrada en GitHub** (*Approve*; un aviso por chat
  no cuenta). Tipo de merge: **merge commit**.
- Un PR = una tarea. Si crece demasiado, se divide en tareas en el PLAN.

## 5. Pruebas por servicio

La estructura de carpetas está fijada en `docs/PLAN.md` («Convenciones»), porque el pipeline ejecuta cada
tipo de prueba según la etapa (Tabla 2 del enunciado). No se mueven las pruebas a otras carpetas.

## 6. Seguridad

- Ningún secreto en el código ni en los commits. Las variables nuevas van en `.env.example` con un valor falso.
- Si subiste un secreto por error, avisa de inmediato: hay que **revocarlo**, no basta con borrarlo del historial.
- Las rutas `.github/`, `security/`, `scripts/`, `AGENTS.md`, `CLAUDE.md`, `.agents/` y `.claude/` tienen dueños
  en `.github/CODEOWNERS` y requieren su aprobación.
