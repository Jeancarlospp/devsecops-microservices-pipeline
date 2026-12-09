---
name: revision-calidad
description: Revisión de calidad y seguridad del diff de la rama actual contra dev - busca código duplicado, oportunidades de reutilizar o simplificar, nombres confusos, pruebas faltantes y fallos de seguridad OWASP, y corrige lo encontrado. Úsala antes de cerrar una tarea o abrir un PR, o cuando el usuario pida revisar o mejorar el código.
---

# Revisión de calidad

Equivalente, para cualquier IA, de `/simplify` + `/code-review` de Claude Code.
Alcance: **solo** los cambios de la rama actual.

## 1. Obtener el diff

```bash
git fetch origin dev
git diff --stat origin/dev...HEAD
git diff origin/dev...HEAD
```

## 2. Duplicación y reutilización

- Ejecuta `npx --yes jscpd@4 --config .jscpd.json`. Todo bloque duplicado introducido por la rama se
  corrige extrayendo una función o módulo compartido.
- Por cada función nueva, consulta `graphify query` / `graphify def` para ver si ya existe algo igual
  o parecido en el repo. Si existe, reutilízalo.

## 3. Simplicidad y legibilidad

- Funciones de más de ~40 líneas o con más de 3 niveles de anidamiento: divídelas.
- Elimina código muerto, variables sin uso, `console.log`/`print` de depuración y comentarios obvios.
- Nombres claros y consistentes con el resto del servicio.
- Manejo de errores explícito (sin `catch {}` ni `except: pass`).

## 4. Pruebas

- Cada endpoint o función nueva tiene al menos: un caso exitoso, un caso de entrada inválida y, si
  aplica, un caso **sin autenticación (401)** y otro **sin permiso (403)**.
- Ninguna prueba está saltada (`skip`, `xit`, `only`) ni debilitada.

## 5. Seguridad (checklist del proyecto)

- [ ] Sin secretos en el código; variables nuevas documentadas en `.env.example`.
- [ ] Consultas parametrizadas u ORM; nada de concatenar entradas en SQL o comandos.
- [ ] Toda entrada validada (DTO, Pydantic, esquema).
- [ ] Cada endpoint verifica autenticación **y** autorización (rol y dueño del recurso → BOLA/API1, A01).
- [ ] Contraseñas con bcrypt; JWT con secreto de entorno y expiración.
- [ ] Errores sin trazas internas hacia el cliente.
- [ ] En workflows: sin `pull_request_target`, `permissions` mínimos, secretos solo en el job de notificación.

## 6. Corregir y volver a verificar

Corrige lo encontrado en commits `refactor(...)` o `fix(...)`, y vuelve a ejecutar
`python scripts/check.py` hasta que termine con 0. Resume al usuario qué cambiaste y por qué.
