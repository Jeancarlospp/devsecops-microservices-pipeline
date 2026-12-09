---
name: iniciar-tarea
description: Prepara el inicio de una tarea del plan del proyecto (docs/PLAN.md) - carga el contexto del enunciado, actualiza dev, crea la rama feature correcta y fija los criterios de aceptación antes de programar. Úsala siempre que el usuario diga que va a empezar o retomar una tarea (por ejemplo "empecemos la T2.2" o "vamos con productos").
---

# Iniciar tarea

## 1. Identificar la tarea

- Pide o deduce el ID de la tarea (ej. `T2.2`). Búscala en `docs/PLAN.md`.
- Comprueba que **sus dependencias estén terminadas (✅)**. Si no lo están, avisa y no empieces.
- Comprueba que el usuario sea el responsable indicado; si no lo es, pregúntale si se reasignó.

## 2. Cargar contexto (obligatorio)

1. Si en esta sesión no se ha leído, lee `docs/ENUNCIADO.md` completo.
2. Relee las secciones del enunciado que la tarea indica en la columna «Cubre» del PLAN.
3. Lee `AGENTS.md` (reglas) si no está ya en contexto.
4. Orienta el código con graphify:
   - `graphify update .` (si el grafo no existe o está desactualizado);
   - `graphify query "<tema de la tarea>"`;
   - `graphify def` / `graphify callers` sobre lo que vayas a tocar.

## 3. Verificar entorno

Si no se hizo en esta sesión, ejecuta la skill `verificar-entorno`. Sin código 0, no continúes.

## 4. Preparar la rama

```bash
git status                      # debe estar limpio; si no, pregunta qué hacer con los cambios
git switch dev
git pull --ff-only origin dev
git switch -c feature/<id>-<nombre>   # el nombre exacto está en docs/PLAN.md
```

Nunca trabajes directamente sobre `dev`, `test` o `main`.

## 5. Antes de programar

Escribe al usuario un resumen corto:

- **Qué** se va a construir (en 2–3 líneas).
- **Criterios de aceptación** copiados del PLAN.
- **Pruebas** que se agregarán y qué comprobará cada una.
- **Commits previstos** (los del PLAN, ajustados si hace falta).
- **Requisitos del enunciado** que cubre (sección y número).

Espera confirmación del usuario si algo del plan no está claro. Luego implementa commit por commit,
con las pruebas en el mismo commit que la funcionalidad. Al terminar, usa la skill `cerrar-tarea`.
