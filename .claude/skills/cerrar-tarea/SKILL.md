---
name: cerrar-tarea
description: Cierra una tarea del plan - ejecuta la puerta de calidad (scripts/check.py), la revisión de calidad, hace push de la rama feature y abre el Pull Request hacia dev con la plantilla y el revisor correctos. Úsala cuando el usuario diga que terminó una tarea o quiera abrir el PR. Si algo falla, la tarea no se cierra.
---

# Cerrar tarea

Regla dura (`AGENTS.md`, sección 5): **si `scripts/check.py` no termina con 0, la tarea no se cierra
y no se pasa a la siguiente.**

## 1. Comprobaciones previas

- Estás en una rama `feature/*` (nunca en `dev`, `test` o `main`).
- Todos los criterios de aceptación de la tarea en `docs/PLAN.md` están cumplidos. Repásalos uno por uno.

## 2. Puerta de calidad

```bash
python scripts/check.py        # Windows: py -3.12 scripts/check.py
```

- Si falla: corrige la causa real (no la prueba) y repite hasta obtener 0.

## 3. Revisión de calidad

- Codex u otras IAs: ejecuta la skill `revision-calidad`.
- Claude Code: ejecuta `/simplify` y luego `/code-review`.
- Si hubo correcciones, vuelve al paso 2.

## 4. Commits y push

- Revisa `git log --oneline origin/dev..HEAD`: los mensajes siguen `tipo(scope): descripción`
  (ver `CONTRIBUTING.md`) y no hay commits del tipo «wip» o «arreglos». Si los hay, propón al usuario
  reordenarlos antes de publicar (solo en su rama feature).
- `git push -u origin HEAD`

## 5. Abrir el Pull Request

- Título: `[T<id>] <descripción corta>` (ej. `[T2.2] Servicio productos con CRUD protegido por rol`).
- Cuerpo: completa **todas** las secciones de `.github/pull_request_template.md`, pegando el resumen
  final de `scripts/check.py`.
- Revisor: `@Jeancarlospp`; si el autor es Jeancarlo, `@josu4ss`.

```bash
gh pr create --base dev --title "[T<id>] ..." --body-file <archivo-con-la-plantilla-completa> --reviewer <revisor>
```

## 6. Después del PR

- Informa al usuario el enlace del PR y que debe esperar el CI en verde y la aprobación del revisor.
- La IA **no** mergea ni aprueba PRs.
- Cuando el PR se mergee, marca la tarea con ✅ en `docs/PLAN.md` dentro de la siguiente tarea
  (o en un PR `docs(repo)` aparte).
