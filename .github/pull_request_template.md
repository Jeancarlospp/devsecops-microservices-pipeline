## Tarea

<!-- ID y nombre de la tarea de docs/PLAN.md, por ejemplo: T2.2 · Microservicio productos -->
**Tarea:** T
**Requisitos del enunciado que cubre:** <!-- sección y número, por ejemplo 4.3 req. 7 -->
**Escenario que evidencia (si aplica):** <!-- E01 … E12 -->

## Qué cambia

-

## Cómo se probó

<!-- Pega el resumen final de: python scripts/check.py -->

```
```

## Definition of Done

- [ ] La rama sale de `dev` actualizado y el PR apunta a la rama correcta.
- [ ] `python scripts/check.py` termina con código 0 (lint, formato, pruebas, duplicación, skills, vulnminer).
- [ ] Se cumplen todos los criterios de aceptación de la tarea en `docs/PLAN.md`.
- [ ] Cada funcionalidad nueva tiene pruebas (caso exitoso, entrada inválida y, si aplica, 401/403).
- [ ] Se ejecutó la revisión de calidad (`revision-calidad` en Codex · `/simplify` y `/code-review` en Claude Code).
- [ ] No hay secretos en el código; las variables nuevas están en `.env.example`.
- [ ] Los commits siguen `tipo(scope): descripción` y no hay commits «wip».
- [ ] No se desactivaron, borraron ni debilitaron pruebas o controles.
