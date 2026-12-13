# Política de ramas y controles obligatorios

Este documento describe las reglas activas del ruleset `proteccion-ramas-principales` del repositorio
`Jeancarlospp/devsecops-microservices-pipeline`. La configuración exportada desde GitHub está en
[`rulesets/proteccion-ramas-principales.json`](rulesets/proteccion-ramas-principales.json).

## Flujo permitido

| Rama de origen | Rama de destino | Uso |
|---|---|---|
| `feature/*` | `dev` | Integrar una tarea mediante Pull Request. |
| `dev` | `test` | Promover los cambios integrados a pruebas funcionales. |
| `test` | `main` | Publicar una versión estable validada. |

Las demás combinaciones se rechazan mediante el check `validar-ramas`. No se permiten pushes directos a las ramas
protegidas.

## Ruleset activo

El ruleset de tipo **branch** se aplica a `dev`, `test` y `main`, con enforcement **Active**. La lista de bypass está
vacía (`"bypass_actors": []` en la exportación) y la API informa `current_user_can_bypass: never` también para el
administrador del repositorio: nadie puede saltarse las reglas.

Exige estas reglas:

- Pull Request antes de integrar, con una aprobación.
- Aprobación de un dueño de código y aprobación del último push; las aprobaciones obsoletas se descartan después de
  un nuevo push.
- Aprobación extra para cambios sin atribución de autor verificable.
- Checks `validar-ramas` y `control-seguridad` completados correctamente. El check agregado es necesario porque GitHub
  puede tratar como exitoso un job omitido; `control-seguridad` verifica que cada etapa aplicable realmente haya pasado.
- Bloqueo de borrado y de force push.
- Solo se permite el método de merge commit.

La política de checks no exige que la rama de destino esté actualizada con la rama base (`strict_required_status_checks_policy`
es `false`); el flujo de promoción y la validación final comprueban la procedencia y el estado de la rama.

## Cumplimiento de las políticas de la sección 4.2

| # | Política del enunciado | Cómo se cumple | Evidencia |
|---|---|---|---|
| 1 | Prohibir el `push` directo a `dev`, `test` y `main` | Regla *pull_request*: toda actualización de una rama protegida pasa por un PR; *non_fast_forward* impide el force push | E11 |
| 2 | Integrar solo mediante Pull Request | Regla *pull_request* con una aprobación y solo merge commit | Todos los PR |
| 3 | Ejecución exitosa obligatoria de los controles de seguridad | Check obligatorio `control-seguridad`, que exige el éxito de cada control de la Tabla 2 | E02, E08, E09 |
| 4 | Validar automáticamente origen y destino | Check obligatorio `validar-ramas` (`scripts/validar_ramas.py`, ejecutado desde `dev`) | E03, E04, E05 |
| 5 | Impedir que se omitan etapas del flujo | `validar-ramas` solo acepta `feature/*` → `dev` → `test` → `main`; hacia `main`, `validacion-final` exige el último commit de `test` | E05, E07 |
| 6 | Impedir que usuarios no autorizados omitan los controles | Bypass vacío (ni el administrador puede saltarlo) y checks aceptados solo desde la app GitHub Actions (`integration_id` 15368) | Exportación del ruleset |
| 7 | Controles como verificaciones obligatorias en rulesets | Regla *required_status_checks* con `validar-ramas` y `control-seguridad` | Exportación del ruleset |
| 8 | Volver a ejecutar los controles con cada commit nuevo | El pipeline se dispara con `synchronize`; las aprobaciones anteriores se descartan y debe aprobar alguien distinto del último push | E10 |
| 9 | Proteger el pipeline y el modelo contra cambios no autorizados | CODEOWNERS en `.github/`, `security/` y `scripts/` con revisión obligatoria de un dueño; los scripts de control salen de `dev` y la huella SHA256 del modelo se verifica en el análisis y en la validación final | E08 |

## Dueños de código

`.github/CODEOWNERS` asigna `@Jeancarlospp` como dueño general. Las rutas críticas (`.github/`, `security/`, `scripts/`
y la configuración de los asistentes) también tienen a `@josu4ss` como dueño. En `services/productos/`, el dueño es
`@AlexanderToapanta` junto con Jeancarlo; `auth` y `pedidos` asignan a Josue junto con Jeancarlo. Con la revisión de
CODEOWNERS exigida, las rutas críticas requieren una aprobación de alguno de sus dueños.

## Cómo comprobar la configuración

La copia versionada se obtiene con el comando siguiente, desde una cuenta administradora (para las demás cuentas
GitHub omite `bypass_actors`):

```bash
gh api repos/Jeancarlospp/devsecops-microservices-pipeline/rulesets/29140584
```

Para revisar los checks de un PR, abrir la sección **Checks**. La protección contra el push directo se demuestra con
el escenario E11: `git push origin <rama>:dev` debe ser rechazado por GitHub con un error de reglas del repositorio.
El intento es seguro, porque el ruleset lo rechaza antes de modificar la rama, y ese rechazo es la evidencia.

La validación final hacia `main` consulta las reglas de `dev`, `test` y `main` y falla si falta un check obligatorio,
la revisión de Code Owners, la protección contra borrado o el bloqueo de force push.
