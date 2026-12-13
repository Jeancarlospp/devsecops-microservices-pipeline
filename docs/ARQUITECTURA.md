# Arquitectura de la solución

La solución integra cuatro piezas que trabajan juntas en cada solicitud de integración:

- el **repositorio** con sus ramas protegidas;
- el **pipeline de GitHub Actions**, que ejecuta los controles;
- el **modelo de minería de datos vulnminer**, que analiza el código de los microservicios y clasifica las posibles
  vulnerabilidades según OWASP Top 10:2025 y OWASP API Security Top 10:2023;
- el **bot de Telegram**, que avisa al equipo cuando una integración se bloquea.

El proyecto analizado es una tienda formada por tres microservicios: `auth`, `productos` y `pedidos`.

Los diagramas están en Mermaid; GitHub los muestra como imagen al abrir este archivo.

## 1. Vista general

```mermaid
flowchart LR
    dev(["Desarrollador"]) -->|"push a feature/*"| repo[("Repositorio GitHub<br/>dev · test · main")]
    repo -->|"Pull Request"| gha

    subgraph gha ["GitHub Actions · pipeline.yml"]
        direction TB
        ramas["Validación de ramas"]
        pruebas["Build y pruebas<br/>de los microservicios"]
        analisis["Análisis de seguridad<br/>con vulnminer"]
        control["control-seguridad<br/>(resultado de todos los controles)"]
        ramas --> pruebas & analisis
        pruebas & analisis --> control
    end

    motor[["Motor vulnminer<br/>modelo SEMMA + huella SHA256<br/>(tomado de la rama base)"]] --> analisis
    analisis --> reporte["Reporte JSON y HTML<br/>(artefacto) + Job Summary"]
    analisis -->|"código 1 o 2"| bot["Bot de Telegram"] --> grupo(["Grupo del equipo"])

    control --> ruleset{"Ruleset<br/>checks obligatorios<br/>+ aprobación"}
    ruleset -->|"todo en verde"| merge["Merge habilitado"]
    ruleset -->|"algún control falla"| bloqueo["Merge bloqueado"]
    merge -->|"integración en main"| release["release.yml<br/>versión estable vX.Y.Z"]
```

| Componente | Ubicación | Función |
|---|---|---|
| Ramas protegidas | ruleset `proteccion-ramas-principales` ([`RAMAS.md`](RAMAS.md)) | Impide el push directo y exige PR, aprobación de un code owner y los checks `validar-ramas` y `control-seguridad` |
| Pipeline de control | [`.github/workflows/pipeline.yml`](../.github/workflows/pipeline.yml) | Se ejecuta en cada PR hacia `dev`, `test` o `main` y en cada commit nuevo del PR |
| Versión estable | [`.github/workflows/release.yml`](../.github/workflows/release.yml) | Crea la etiqueta y la release al integrar en `main` |
| Modelo de minería de datos | [`security/vulnminer/`](../security/vulnminer/) | Detecta y clasifica vulnerabilidades; termina con código 0, 1 o 2 (Tabla 1) |
| Scripts del pipeline | [`scripts/`](../scripts/) | Validación de ramas, resumen del análisis, control de seguridad, validación final, versión y notificación |
| Notificaciones | [`scripts/notificar_telegram.py`](../scripts/notificar_telegram.py) | Envía la alerta a Telegram con los datos de la sección 4.5.1 |
| Microservicios | [`services/`](../services/) y [`docker-compose.yml`](../docker-compose.yml) | Proyecto que se analiza y se prueba |

## 2. Flujo de ramas

Las únicas integraciones permitidas son `feature/* → dev`, `dev → test` y `test → main`. Cualquier otra combinación la
rechaza el job `validar-ramas`, y el push directo a una rama protegida lo rechaza GitHub.

```mermaid
flowchart LR
    f["feature/*"] -->|"PR"| d["dev"] -->|"PR"| t["test"] -->|"PR"| m["main"]
    f -. "bloqueado (E03)" .-> t
    f -. "bloqueado (E04)" .-> m
    d -. "bloqueado (E05)" .-> m
    p(["push directo"]) -. "rechazado (E11)" .-> d

    linkStyle 0,1,2 stroke:#2e7d32,stroke-width:2px
    linkStyle 3,4,5,6 stroke:#c62828,stroke-width:2px
```

Cada integrante crea su rama `feature/*` desde `dev`. La rama `dev` reúne las funcionalidades, `test` valida la
integración completa y `main` contiene solo versiones estables.

## 3. Pipeline de control

El pipeline se dispara con el evento `pull_request`: al abrir el PR, con cada commit nuevo, al reabrirlo y al
editarlo (por ejemplo, si se cambia su rama destino). Los
controles que se ejecutan dependen de la rama destino (Tabla 2 del enunciado):

```mermaid
flowchart TD
    pr(["Pull Request"]) --> vr["validar-ramas"]
    vr --> bp["build-pruebas<br/>auth · productos · pedidos"]
    vr --> ph["pruebas-herramientas<br/>motor y scripts"]
    vr --> av["analisis-vulnminer"]
    bp --> e2e["e2e<br/>(solo hacia test y main)"]
    av -->|"código ≠ 0"| tg["notificar-telegram"]
    bp & e2e & ph & av --> vf["validacion-final<br/>(solo hacia main)"]
    vr & bp & e2e & ph & av & vf --> cs["control-seguridad"]
```

| Control | Hacia `dev` | Hacia `test` | Hacia `main` |
|---|:---:|:---:|:---:|
| Validación de rama origen y destino | ✓ | ✓ | ✓ |
| Compilación y pruebas unitarias y de integración | ✓ | ✓ | ✓ |
| Pruebas de API, autenticación y autorización | | ✓ | ✓ |
| Pruebas de extremo a extremo con Docker Compose | | ✓ | ✓ |
| Pruebas del motor de análisis y de los scripts | ✓ | ✓ | ✓ |
| Análisis con vulnminer | archivos modificados | archivos modificados | proyecto completo |
| Validación final (procedencia, pruebas, reporte, modelo y protección de ramas) | | | ✓ |

**`control-seguridad`** es el check obligatorio que resume todo: falla si algún control falló, se canceló o se omitió
sin corresponder a la rama destino. Hace falta porque GitHub considera exitoso un job omitido; si se exigiera cada job
por separado, un control que no llegó a ejecutarse dejaría pasar el merge.

**`validacion-final`** se ejecuta solo hacia `main` y comprueba que:

- el PR venga de `test` y su commit sea exactamente la punta de `test`;
- las pruebas por servicio, las de extremo a extremo y las del motor hayan pasado;
- el análisis del proyecto completo esté aprobado y corresponda al mismo commit;
- el modelo coincida con su huella SHA256;
- `dev`, `test` y `main` sigan protegidas con todas las políticas de la sección 4.2.

## 4. Integración del modelo de minería de datos

vulnminer es el modelo construido con la metodología SEMMA en el Laboratorio 1. El pipeline no lo reentrena: carga el
archivo `vulnminer.joblib`, que ya contiene las transformaciones de la etapa *Modify* y los clasificadores ajustados.

```mermaid
flowchart TD
    a["Código del PR con su historial"] --> b["Motor de confianza<br/>código, dependencias y huella de la rama base"]
    b --> c{"¿La huella SHA256<br/>del modelo coincide?"}
    c -->|"no"| e2["Código 2<br/>error de ejecución"]
    c -->|"sí"| d["Segmentación en unidades<br/>funciones, rutas y configuración"]
    d --> f["Características<br/>TF-IDF de tokens y caracteres<br/>+ 149 indicadores de seguridad"]
    f --> g["Detector: SVM lineal calibrada<br/>+ combinación con la evidencia estática"]
    g --> h["Clasificación OWASP Top 10:2025,<br/>API Security Top 10:2023 y CWE<br/>+ severidad estimada"]
    h --> i{"Política --fail-on cualquiera"}
    i -->|"sin hallazgos"| e0["Código 0<br/>continúa"]
    i -->|"hallazgos bloqueantes"| e1["Código 1<br/>merge bloqueado"]
    e0 & e1 & e2 --> r["Reporte JSON y HTML (artefacto, 30 días)<br/>+ resumen en el Job Summary"]
```

| Código | Significado | Efecto en el pipeline |
|---|---|---|
| 0 | Sin vulnerabilidades bloqueantes | El análisis pasa |
| 1 | Vulnerabilidades que incumplen la política | El análisis falla, el merge se bloquea y se notifica |
| 2 | Error de ejecución (incluido un modelo alterado) | Bloqueo preventivo y notificación |

Cada hallazgo del reporte incluye el microservicio, el archivo y la línea, la categoría OWASP, el CWE, la confianza del
modelo, la severidad, la evidencia y una recomendación. El reporte guarda además el commit, el PR, las ramas y el
resultado general.

**Por qué el motor sale de la rama base.** Si el PR pudiera modificar el motor, el análisis o la huella, un cambio
malicioso podría debilitar el control que lo evalúa. Por eso el pipeline extrae el motor y la huella de la rama
destino (o de `dev` en la primera promoción) fuera del espacio de trabajo del PR, y solo toma del PR el archivo del
modelo, que se verifica contra esa huella antes de cargarlo.

## 5. Notificaciones mediante Telegram

```mermaid
sequenceDiagram
    participant A as analisis-vulnminer
    participant N as notificar-telegram
    participant T as Telegram Bot API
    participant G as Grupo del equipo
    A->>A: código 1 o 2, publica el reporte como artefacto
    A->>N: código de salida y nombre del artefacto
    N->>N: descarga el notificador de dev y el reporte
    N->>T: sendMessage con TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID
    alt envío correcto
        T->>G: alerta de merge bloqueado
    else fallo de Telegram
        T-->>N: error HTTP
        N->>N: registra una advertencia en el run (el merge sigue bloqueado)
    end
```

El mensaje incluye el repositorio, el desarrollador, el PR, el commit, las ramas, los microservicios afectados, cada
vulnerabilidad con su categoría y severidad, el total, el estado de la integración y el enlace al run. No incluye
fragmentos de código.

Las credenciales están en *GitHub Secrets* y solo existen en el paso que envía el mensaje. El notificador se toma de
`dev`, así que el código del PR nunca se ejecuta junto a los secretos. El job tiene `continue-on-error`: un fallo del
canal de notificación queda registrado pero no cambia el resultado de la integración (E12).

## 6. Microservicios del proyecto analizado

```mermaid
flowchart LR
    c(["Cliente"]) -->|"1. registro y login"| auth["auth · NestJS<br/>puerto 3001"]
    auth -->|"JWT HS256<br/>sub · email · rol"| c
    c -->|"2. catálogo / administración<br/>Bearer JWT"| prod["productos · FastAPI<br/>puerto 8000"]
    c -->|"3. crear pedido<br/>Bearer JWT"| ped["pedidos · Express<br/>puerto 3002"]
    ped -->|"consulta el precio y reserva stock<br/>con el mismo JWT"| prod
    auth --- dba[("SQLite<br/>auth.db")]
    prod --- dbp[("SQLite<br/>productos.db")]
    ped --- dbd[("SQLite<br/>pedidos.db")]
```

| Servicio | Tecnología | Responsabilidad | Roles |
|---|---|---|---|
| `auth` | TypeScript · NestJS | Registro, login y emisión del JWT | crea clientes; el admin se crea al arrancar |
| `productos` | Python · FastAPI | Catálogo, búsqueda y stock | consulta pública; administración solo `admin`; reserva solo `cliente` |
| `pedidos` | JavaScript · Express | Pedidos de los clientes | el cliente ve solo los suyos; el admin, todos |

Los tres servicios validan el mismo JWT con un secreto compartido que llega por variable de entorno, y cada endpoint
comprueba el rol. Docker Compose los levanta con contenedores de solo lectura, sin privilegios adicionales y con los
puertos publicados únicamente en `127.0.0.1`. El contrato completo de la API está en [`API.md`](API.md).

## 7. Decisiones de seguridad del pipeline

| Decisión | Motivo |
|---|---|
| Disparo con `pull_request`, nunca con `pull_request_target` | El código del PR se ejecuta sin acceso a los secretos del repositorio |
| Permiso `contents: read` en todo el pipeline | Ningún job puede modificar el repositorio; solo `release.yml` escribe, y únicamente al integrar en `main` |
| Validador, scripts de control, motor y notificador tomados de ramas de confianza | Un PR no puede alterar los controles que lo evalúan |
| Huella SHA256 del modelo verificada en el análisis y en la validación final | Un modelo dañado o manipulado detiene el análisis con código 2 |
| `control-seguridad` y `validar-ramas` como únicos checks obligatorios | Un control omitido o cancelado no puede contar como aprobado |
| CODEOWNERS en `.github/`, `security/` y `scripts/` con revisión obligatoria | Los cambios al pipeline y al modelo requieren la aprobación de un responsable (política 9) |
| Acciones de GitHub fijadas por commit | Una actualización maliciosa de una acción no entra al pipeline sin revisión |
| Un commit nuevo cancela la ejecución anterior del mismo PR | El resultado visible siempre corresponde al último commit |
