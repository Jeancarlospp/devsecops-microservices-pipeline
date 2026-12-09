---
name: cerrar-tarea
description: Cierra una tarea del plan - ejecuta la puerta de calidad (scripts/check.py), la revisión de calidad, revisa los commits y le entrega al usuario el título y la descripción del Pull Request hacia dev. La IA no hace push ni crea el PR. Úsala cuando el usuario diga que terminó una tarea o quiera abrir el PR. Si algo falla, la tarea no se cierra.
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

## 4. Revisar los commits (sin push)

- Revisa `git log --oneline origin/dev..HEAD`: los mensajes siguen `tipo(scope): descripción`
  (ver `CONTRIBUTING.md`) y no hay commits del tipo «wip» o «arreglos». Si los hay, propón al usuario
  reordenarlos antes de publicar (solo en su rama feature).
- Ningún commit lleva `Co-Authored-By` ni otra línea que atribuya el trabajo a la IA.
- **La IA no hace push.** Indícale al usuario que lo haga él: `git push -u origin HEAD`.

## 5. Datos del Pull Request (lo crea el usuario en la web de GitHub)

No uses `gh pr create` ni crees archivos para el cuerpo del PR. Escribe en el chat, de forma breve:

- Base: `dev`.
- Título: `[T<id>] <descripción corta>` (ej. `[T2.2] Servicio productos con CRUD protegido por rol`).
- Descripción: dos o tres líneas con qué cambia y el resultado de `scripts/check.py`. El usuario la pega
  en la plantilla del PR.
- Revisor: `Jeancarlospp`; si el autor es Jeancarlo, `josu4ss`.

## 6. Después del PR

- Recuérdale al usuario que espere el CI en verde y la aprobación del revisor.
- La IA **no** mergea ni aprueba PRs.
- Cuando el PR se mergee, marca la tarea con ✅ en `docs/PLAN.md` dentro de la siguiente tarea
  (o en un PR `docs(repo)` aparte).
