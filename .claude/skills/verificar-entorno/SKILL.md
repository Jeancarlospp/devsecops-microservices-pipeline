---
name: verificar-entorno
description: Comprueba que la máquina (Windows o Linux) tiene todas las herramientas obligatorias del proyecto antes de empezar a trabajar. Úsala al inicio de cada sesión, cuando un comando falle por una herramienta faltante, o cuando el usuario pregunte qué debe instalar.
---

# Verificar entorno

Objetivo: que nadie empiece una tarea sin el entorno completo (regla de `AGENTS.md`, sección 3).

## Pasos

1. Ejecuta el verificador desde la raíz del repo:
   - Linux / macOS: `python3 scripts/verificar_entorno.py`
   - Windows (PowerShell): `py -3.12 scripts/verificar_entorno.py`
2. Lee la tabla. Cada fila dice `OK`, `FALTA` u `OPCIONAL`, y para lo que falta imprime el comando de
   instalación según el sistema operativo detectado.
3. Si el código de salida es distinto de 0:
   - Explica al usuario, en una lista corta, qué falta y el comando exacto para instalarlo
     (el que imprime el script; la guía completa está en `docs/ENTORNO.md`).
   - **No empieces ninguna tarea** hasta que el usuario lo instale y el script devuelva 0.
   - No instales software del sistema por tu cuenta sin que el usuario lo confirme.
4. Si devuelve 0, confirma «Entorno listo» y continúa con la skill `iniciar-tarea`.

## Notas por sistema

- **Windows**: Docker Desktop requiere WSL2 activado. Tras instalar con `winget`, cierra y abre la
  terminal para que el `PATH` se actualice. Usa `py -3.12` en lugar de `python3`.
- **Linux**: si `docker` exige `sudo`, agrega el usuario al grupo `docker` y vuelve a iniciar sesión.
- Pasos por clon que el script también revisa: `pre-commit install`, `graphify hook install`,
  `graphify update .`.
