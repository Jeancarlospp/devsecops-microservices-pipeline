# Evidencias de los escenarios E01–E12

Cada escenario de la Tabla 3 del enunciado se ejecuta de verdad (PR, push o cambio de secreto) y se documenta en un
archivo `EXX.md` (por ejemplo `E02.md`) con la plantilla de abajo. La columna **Entregable 9** marca los escenarios que
la sección 6 del enunciado pide además como evidencia explícita.

| ID | Escenario | Resultado esperado | Entregable 9 | Archivo | Estado |
|---|---|---|:---:|---|---|
| E01 | feature → dev sin hallazgos bloqueantes | Controles exitosos y merge habilitado | ✓ | [E01.md](E01.md) | ✅ |
| E02 | feature → dev con vulnerabilidades bloqueantes | Merge bloqueado y notificación enviada | ✓ | [E02.md](E02.md) | ✅ |
| E03 | feature → test | Integración bloqueada | ✓ | [E03.md](E03.md) | ✅ |
| E04 | feature → main | Integración bloqueada | ✓ | [E04.md](E04.md) | ✅ |
| E05 | dev → main | Integración bloqueada | ✓ | [E05.md](E05.md) | ✅ |
| E06 | dev → test con controles exitosos | Promoción habilitada | ✓ | [E06.md](E06.md) | ✅ |
| E07 | test → main con controles exitosos | Integración final habilitada | ✓ | [E07.md](E07.md) | ✅ |
| E08 | Fallo durante la ejecución del modelo | Bloqueo preventivo del merge | ✓ | [E08.md](E08.md) | ✅ |
| E09 | Fallo durante las pruebas automatizadas | Integración bloqueada | | [E09.md](E09.md) | ✅ |
| E10 | Corrección de vulnerabilidades y nuevo commit | Nueva ejecución del pipeline | ✓ | [E10.md](E10.md) | ✅ |
| E11 | Push directo a una rama protegida | Operación rechazada | | [E11.md](E11.md) | ✅ |
| E12 | Fallo en el envío a Telegram | Error registrado sin modificar el bloqueo del merge | | [E12.md](E12.md) | ✅ |

## Orden recomendado

1. E11 y E03–E05: protección y validación de ramas (no necesitan código nuevo).
2. E01; E02 y luego E10 en el mismo PR (primero bloqueado, después corregido con un commit nuevo); E08, E09 y E12.
3. E06 y E07 al final, junto con el cierre (F5): cada integración en `main` crea una release, así que una sola
   promoción final deja la versión estable como `v1.0.0`.

Los PR de demostración de E02/E10, E03, E04, E05, E08 y E09 se cierran sin mergear después de capturar la evidencia.

## Capturas

- Se guardan en `docs/evidencias/img/` con el nombre `EXX-descripcion.png` (por ejemplo `E02-telegram.png`).
- Máximo 1 MB por imagen (lo exige el pre-commit); una captura de pantalla normal pesa entre 100 y 400 KB.
- Sin datos sensibles: ni tokens, ni otras pestañas, ni notificaciones personales.
- Las mismas imágenes se reutilizan en el informe final en PDF.

## Plantilla de `EXX.md`

```markdown
# EXX · <escenario>

**Resultado esperado (Tabla 3):** <texto del enunciado>
**Fecha:** <dd/mm/aaaa>

## Cómo se ejecutó

- Rama: `feature/eXX-...` · PR: <enlace> · Run de GitHub Actions: <enlace>
- Cambio o comando que provoca el escenario: <descripción>

## Resultado obtenido

<qué pasó, con las capturas>

![<descripción>](img/EXX-<descripcion>.png)

## Reporte del análisis

<artefacto `reporte-vulnminer-prN-intentoM` o extracto del JSON, sin fragmentos de código sensibles>

## Telegram (si aplica)

![Notificación en el grupo](img/EXX-telegram.png)

## Conclusión

<el resultado coincide con el esperado y por qué>
```
