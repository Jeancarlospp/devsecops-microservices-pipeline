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
vacía; la API informa `current_user_can_bypass: never` para la cuenta que hizo la consulta.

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

## Dueños de código

`.github/CODEOWNERS` asigna `@Jeancarlospp` como dueño general. Las rutas críticas (`.github/`, `security/`, `scripts/`
y la configuración de los asistentes) también tienen a `@josu4ss` como dueño. En `services/productos/`, el dueño es
`@AlexanderToapanta` junto con Jeancarlo; `auth` y `pedidos` asignan a Josue junto con Jeancarlo. Con la revisión de
CODEOWNERS exigida, las rutas críticas requieren una aprobación de alguno de sus dueños.

## Cómo comprobar la configuración

La copia versionada se obtiene con:

```powershell
gh api repos/Jeancarlospp/devsecops-microservices-pipeline/rulesets/29140584
```

Para revisar los checks de un PR, abrir la sección **Checks**. Para comprobar que una rama está protegida, el envío
directo debe ser rechazado por GitHub; no se debe ejecutar una prueba de push contra `dev`, `test` o `main` porque
sería un intento real de modificar una rama compartida.

La validación final hacia `main` consulta las reglas de `dev`, `test` y `main` y falla si falta un check obligatorio,
la revisión de Code Owners, la protección contra borrado o el bloqueo de force push.
