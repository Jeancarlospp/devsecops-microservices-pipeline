# Proyecto Integrador Parcial II — Enunciado completo

> **Fuente:** documento *Proyecto Integrador Parcial II*, Universidad de las Fuerzas Armadas ESPE.
> Este archivo transcribe **íntegramente** el enunciado entregado por el docente, en formato Markdown.
> Las figuras del PDF original se describen en detalle (texto, cajas, flechas y leyendas) para que el
> contenido completo quede disponible en el repositorio.
>
> No modificar el contenido de los requisitos. Si el docente publica cambios, actualizar este archivo
> indicando la fecha del cambio.

---

**Universidad de las Fuerzas Armadas ESPE**
**Departamento de Ciencias de la Computación**
**Carrera de Ingeniería en Software**

**Desarrollo de Software Seguro**

## Proyecto Integrador Parcial II

**Docente:** Prof. Geovanny Cudco

---

## Índice

1. [Tema](#1-tema)
2. [Objetivos](#2-objetivos)
3. [Descripción](#3-descripción)
4. [Requerimientos](#4-requerimientos)
   - 4.1 [Arquitectura del proyecto](#41-arquitectura-del-proyecto)
   - 4.2 [Gestión y protección de ramas](#42-gestión-y-protección-de-ramas)
   - 4.3 [Integración del modelo de minería de datos](#43-integración-del-modelo-de-minería-de-datos)
   - 4.4 [Automatización mediante GitHub Actions](#44-automatización-mediante-github-actions)
   - 4.5 [Sistema de notificaciones mediante Telegram](#45-sistema-de-notificaciones-mediante-telegram)
   - 4.6 [Validación integral de la solución](#46-validación-integral-de-la-solución)
5. [Flujo de trabajo](#5-flujo-de-trabajo)
6. [Entregables](#6-entregables)
7. [Fecha de entrega y criterios de evaluación](#7-fecha-de-entrega-y-criterios-de-evaluación)
8. [Anexo: lista de verificación derivada del enunciado](#anexo-lista-de-verificación-derivada-del-enunciado)

---

## 1. Tema

Implementación de un pipeline DevSecOps para la detección automatizada de vulnerabilidades mediante
minería de datos y GitHub Actions en arquitecturas de microservicios.

## 2. Objetivos

### 2.1. Objetivo general

Implementar un mecanismo automatizado de detección y clasificación de vulnerabilidades en proyectos
de software basados en arquitecturas de microservicios, mediante la integración de un modelo de
minería de datos en un pipeline de integración continua, que permita controlar la incorporación de
cambios al repositorio y reducir la introducción de vulnerabilidades durante el proceso de desarrollo.

### 2.2. Objetivos específicos

- Integrar el modelo de minería de datos desarrollado previamente en un flujo de integración continua
  mediante GitHub Actions.
- Automatizar la detección y clasificación de vulnerabilidades presentes en los cambios realizados por
  los desarrolladores, considerando OWASP Top 10 2025 y OWASP API Security Top 10.
- Implementar una estrategia de gestión de ramas que garantice la incorporación progresiva y
  controlada de cambios en el repositorio.
- Establecer mecanismos automatizados de aprobación y bloqueo de solicitudes de integración en
  función de los resultados del análisis de seguridad.
- Implementar un sistema de notificaciones mediante Telegram que permita informar a los
  desarrolladores sobre las vulnerabilidades detectadas.
- Validar el funcionamiento del pipeline mediante escenarios de integración exitosos y rechazados.

## 3. Descripción

### Figura 1: Arquitectura propuesta para el control automatizado de vulnerabilidades mediante GitHub Actions

> **Descripción de la figura.**
>
> **Encabezado superior:** «Flujo obligatorio: feature → dev → test → main».
>
> **Bloque izquierdo — Desarrollador** (icono de persona con `</>` y una laptop):
> - Texto: «Trabaja localmente en su equipo, realiza commit y push al repositorio.»
> - Recuadro «Los desarrolladores crean ramas feature» con las ramas de ejemplo:
>   `feature/login`, `feature/pagos`, `feature/reportes`, `…`
>
> **Bloque superior — Repositorio GitHub** (etiqueta «Ramas protegidas» con candado):
> - `feature/*` (ramas temporales) → flecha verde «Pull Request / Merge Request» → **dev** (candado,
>   «Integración de cambios») → flecha verde «Promoción / Merge» → **test** (candado, «Validación
>   previa») → flecha verde «Promoción / Merge» → **main** (candado, «Versión estable / producción»).
> - Tres flechas rojas discontinuas con una ✗ y la etiqueta «Bloqueado (no permitido)»:
>   `feature/*` → `test`, `dev` → `main` y `feature/*` → `main`.
> - Banda roja de advertencia: «⚠ **No se pueden saltar ramas.** El flujo permitido es estrictamente:
>   **feature → dev → test → main.**»
>
> **Bloque central — GitHub Actions** (secuencia vertical):
> 1. Disparador: push / pull request
> 2. Intercepta el commit
> 3. Extrae diff y metadatos del commit
> 4. Modelo de minería de datos
> 5. Análisis de vulnerabilidades
> 6. Reglas / políticas de seguridad
> 7. Resultado del análisis
>
> Las ramas feature del desarrollador entran (flecha verde) al bloque GitHub Actions.
>
> **Decisión (rombo amarillo con lupa):** «¿Existen vulnerabilidades?»
> - **Sí** (rojo) → «✗ Se rechaza el merge» → «Notificación por Telegram» → globo de mensaje:
>   «"Vulnerabilidades detectadas en el commit" ("Merge rechazado por hallazgos de seguridad").»
> - **No** (verde) → «Aprobación de merge a dev» → «Análisis de integración en dev» → «Promoción a
>   test» → «Validación en test» → «Promoción a main» → «✔ Merge exitoso / despliegue autorizado».
> - Flecha roja de retorno hacia el desarrollador: «Corregir y reenviar commit».
>
> **Recuadro inferior izquierdo — Reglas de negocio (control y seguridad):**
> - El desarrollador realiza commit desde su equipo local para una solicitud de merge.
> - GitHub Actions intercepta el commit y ejecuta el modelo de minería de datos para verificar
>   vulnerabilidades.
> - Si existen vulnerabilidades: se envía notificación por Telegram y se rechaza el merge.
> - Si no existen vulnerabilidades: se permite el merge.
> - La ruta obligatoria es: feature → dev → test → main.
> - No se pueden saltar ramas.
>
> **Recuadro inferior derecho — Leyenda:**
> - Flecha verde continua: Flujo permitido / secuencial.
> - Flecha roja discontinua con ✗: Flujo bloqueado / no permitido.
> - Candado: Rama protegida (dev, test, main).
> - Icono de rama: Rama feature (temporal).
> - `feature/*`: Rama de desarrollo de nuevas funcionalidades (no protegida, temporal).
> - `dev`: Rama protegida – Integración de cambios.
> - `test`: Rama protegida – Validación previa.
> - `main`: Rama protegida – Versión estable / producción.

Los estudiantes deberán diseñar e implementar un pipeline DevSecOps que permita automatizar el
análisis de seguridad del código fuente de un proyecto de software basado en una arquitectura de
microservicios. Para el desarrollo de la actividad, se deberán considerar los siguientes lineamientos:

- Reutilizar el modelo de minería de datos implementado previamente mediante la metodología SEMMA e
  integrarlo con GitHub Actions para ejecutar automáticamente el análisis de vulnerabilidades ante una
  solicitud de integración (*Pull Request*).
- Cada desarrollador deberá trabajar desde su equipo local mediante ramas temporales de tipo
  `feature`, destinadas a la implementación de nuevas funcionalidades, correcciones o mejoras del
  proyecto.
- El repositorio deberá contar con tres ramas principales: `dev`, `test` y `main`, las cuales deberán
  estar protegidas mediante políticas de integración y seguridad.
- La incorporación de cambios deberá realizarse de manera secuencial, respetando obligatoriamente el
  flujo `feature → dev → test → main`, sin permitir que se omitan etapas.
- Ante cada solicitud de integración, GitHub Actions deberá ejecutar automáticamente el modelo de
  minería de datos para detectar y clasificar las vulnerabilidades presentes en el código fuente.
- En caso de detectar vulnerabilidades, se deberá bloquear la solicitud de integración y enviar una
  notificación mediante Telegram, proporcionando información que facilite la identificación y
  corrección de los hallazgos.
- Cuando no se detecten vulnerabilidades y las validaciones correspondientes sean satisfactorias, se
  deberá habilitar la integración de los cambios en la rama de destino.
- En cada etapa del flujo se deberán ejecutar los controles de seguridad y las pruebas
  correspondientes, garantizando el cumplimiento de las políticas de integración establecidas.
- La solución deberá aplicar los principios de seguridad desde el diseño (*Secure by Design*),
  seguridad temprana (*Shift Left Security*) e integración continua segura (*DevSecOps*).

## 4. Requerimientos

### 4.1. Arquitectura del proyecto

La solución deberá implementar una arquitectura de integración continua segura que permita
automatizar la detección y clasificación de vulnerabilidades en proyectos de software basados en
microservicios, incorporando mecanismos de control de versiones, análisis automatizado y
notificación de eventos de seguridad.

La Figura 2 presenta los componentes principales de la arquitectura propuesta y las interacciones
entre el entorno de desarrollo, el repositorio de código fuente, el pipeline de integración continua,
el modelo de minería de datos y el sistema de notificaciones.

#### Figura 2: Arquitectura del proyecto

> **Descripción de la figura.** Diagrama de componentes con seis cajas y un grupo inferior:
>
> | Componente | Subtítulo |
> |---|---|
> | Desarrolladores | Entorno de desarrollo local |
> | Repositorio GitHub | feature, dev, test, main |
> | GitHub Actions | Pipeline DevSecOps |
> | Modelo de minería de datos | Detección de vulnerabilidades |
> | Políticas de seguridad | OWASP Top 10 y API Security |
> | Telegram Bot API | Notificaciones de seguridad |
>
> **Grupo inferior (recuadro discontinuo) «Proyecto basado en microservicios»:** Microservicio A,
> Microservicio B, Microservicio C.
>
> **Interacciones (flechas):**
> - Desarrolladores → Repositorio GitHub: «Commit / Push». De esa misma línea baja una flecha hacia
>   el Microservicio A (el desarrollador trabaja sobre los microservicios del proyecto).
> - Repositorio GitHub → GitHub Actions: «Pull Request».
> - GitHub Actions → Modelo de minería de datos: «Ejecutar CLI».
> - Modelo de minería de datos → Políticas de seguridad: «Hallazgos».
> - Políticas de seguridad → Repositorio GitHub: «Estado del control».
> - Políticas de seguridad → Telegram Bot API (roja, discontinua): «Alerta».
> - Telegram Bot API → Desarrolladores (roja, discontinua): «Notificación».

Se deberán considerar los siguientes requerimientos:

1. Utilizar un proyecto de software basado en una arquitectura de microservicios.
2. Utilizar GitHub como plataforma de gestión y almacenamiento del código fuente.
3. Integrar el modelo de minería de datos desarrollado previamente.
4. Utilizar GitHub Actions como herramienta de automatización del pipeline.
5. Utilizar Telegram Bot API como mecanismo de notificación de eventos de seguridad.
6. Garantizar la comunicación e integración entre los componentes de la arquitectura.
7. Mantener la trazabilidad de los cambios, resultados del análisis y decisiones de integración.

### 4.2. Gestión y protección de ramas

El repositorio deberá implementar una estrategia de gestión y protección de ramas que garantice un
flujo de integración secuencial, controlado y seguro. Para ello, se deberán definir las ramas
temporales `feature/*` y las ramas principales `dev`, `test` y `main`, cada una con un propósito
específico dentro del proceso de desarrollo e integración.

El repositorio deberá implementar las siguientes ramas:

- **`feature/*`:** ramas temporales destinadas al desarrollo de funcionalidades, correcciones y mejoras.
- **`dev`:** rama destinada a la integración de los cambios realizados por los desarrolladores.
- **`test`:** rama destinada a la ejecución de pruebas funcionales, de integración y de seguridad.
- **`main`:** rama destinada a mantener la versión estable y validada del sistema.

La Figura 3 presenta el flujo obligatorio de integración entre las ramas del repositorio,
identificando las rutas permitidas y las integraciones que deberán bloquearse automáticamente.

#### Figura 3: Flujo de gestión y protección de ramas con integraciones permitidas y bloqueadas

> **Descripción de la figura.**
>
> Cuatro cajas en línea:
> - `feature/*` — «Desarrollo» (morado, sin protección).
> - `dev` — «Integración» — etiqueta superior «Rama protegida».
> - `test` — «Validación» — etiqueta superior «Rama protegida».
> - `main` — «Producción» — etiqueta superior «Rama protegida».
>
> **Integraciones permitidas (flechas verdes con etiqueta «PR»):** `feature/*` → `dev`,
> `dev` → `test`, `test` → `main`.
>
> **Integraciones bloqueadas (flechas rojas discontinuas):**
> - `feature/*` → `test`: «Bloqueado».
> - `dev` → `main`: «Bloqueado».
> - `feature/*` → `main`: «Integración directa bloqueada».
>
> **Leyenda:** flecha verde = Integración permitida; flecha roja discontinua = Integración bloqueada;
> «PR: Pull Request».
>
> **Banda inferior naranja:** «Flujo obligatorio: feature → dev → test → main».

Se deberán implementar las siguientes políticas de protección:

1. Prohibir la incorporación directa de cambios mediante `push` a las ramas `dev`, `test` y `main`.
2. Realizar las integraciones exclusivamente mediante solicitudes de tipo *Pull Request*.
3. Establecer como obligatoria la ejecución exitosa de los controles automatizados de seguridad.
4. Validar automáticamente la rama de origen y la rama de destino de cada solicitud de integración.
5. Impedir que los desarrolladores omitan etapas del flujo de integración establecido.
6. Impedir que usuarios no autorizados omitan los controles obligatorios de seguridad.
7. Configurar los controles de GitHub Actions como verificaciones obligatorias mediante mecanismos de
   protección de ramas o *Repository Rulesets*.
8. Ejecutar nuevamente los controles cuando se incorporen nuevos commits a una solicitud de integración.
9. Proteger los archivos de configuración del pipeline y del modelo de minería de datos contra
   modificaciones no autorizadas.

Las únicas integraciones permitidas serán:

- `feature/*` → `dev`: integración de funcionalidades y correcciones.
- `dev` → `test`: promoción de cambios previamente integrados.
- `test` → `main`: incorporación de cambios previamente validados.

Las siguientes integraciones deberán bloquearse automáticamente:

- `feature/*` → `test`.
- `feature/*` → `main`.
- `dev` → `main`.
- Cualquier otra combinación que incumpla el flujo de integración establecido.

Cada integrante del equipo deberá trabajar en una rama temporal independiente, creada a partir de la
rama `dev`. La Figura 4 presenta un ejemplo de integración colaborativa de funcionalidades
desarrolladas por diferentes integrantes del equipo.

#### Figura 4: Integración colaborativa de ramas feature mediante controles automatizados de seguridad

> **Descripción de la figura.** Tres columnas paralelas que convergen en `dev`:
>
> | Desarrollador | → Commit → | → PR → | → |
> |---|---|---|---|
> | Desarrollador 1 | `feature/login` | Control de seguridad | `dev` |
> | Desarrollador 2 | `feature/pagos` | Control de seguridad | `dev` |
> | Desarrollador 3 | `feature/reportes` | Control de seguridad | `dev` |
>
> Cada rama feature pasa por su propio «Control de seguridad» (caja naranja) antes de llegar a `dev`
> (flechas verdes). Luego, de forma vertical:
> `dev` —«PR y pruebas de integración»→ `test` —«PR y validación final»→ `main`.

En consecuencia, todo cambio desarrollado en una rama `feature/*` deberá integrarse inicialmente en
`dev`, posteriormente promoverse a `test` para su validación y, únicamente después de superar las
pruebas y controles de seguridad, incorporarse en la rama `main`. Este mecanismo permitirá garantizar
la trazabilidad de los cambios, la aplicación progresiva de controles de seguridad y el cumplimiento
de las políticas de integración establecidas.

### 4.3. Integración del modelo de minería de datos

El modelo de minería de datos deberá integrarse como una herramienta automatizada dentro del pipeline
de GitHub Actions, permitiendo analizar los cambios realizados por los desarrolladores, identificar
potenciales vulnerabilidades, clasificarlas según estándares de seguridad y generar información que
permita determinar si una solicitud de integración puede continuar.

La Figura 5 presenta el flujo de procesamiento que deberá implementar el modelo, desde la
identificación de los cambios hasta la generación del reporte y el resultado del análisis.

#### Figura 5: Flujo de procesamiento del modelo de minería de datos para la detección y clasificación de vulnerabilidades

> **Descripción de la figura.**
>
> **Tres entradas (fila superior)** que convergen en la primera etapa:
> - «Commit y Pull Request» (icono de GitHub).
> - «Código fuente» (icono `</>`).
> - «*git diff* y metadatos» (icono de archivo DIFF).
>
> **Secuencia vertical de procesamiento:**
> 1. Extracción de características.
> 2. Preprocesamiento de datos.
> 3. Modelo de minería de datos.
> 4. Clasificación de vulnerabilidades — recibe (líneas discontinuas) los estándares
>    **OWASP Top 10 2025** y **OWASP API Security**.
> 5. Reporte de resultados JSON.
>
> **Decisión (rombo naranja):** «¿Hallazgos bloqueantes?»
> - **No** (verde) → «✔ Análisis exitoso — Código de salida: 0».
> - **Sí** (rojo) → «✗ Análisis rechazado — Código de salida: 1».

El modelo deberá cumplir con los siguientes requerimientos:

1. Identificar los archivos modificados en cada solicitud de integración.
2. Obtener los cambios del código fuente mediante mecanismos como `git diff`.
3. Ejecutar el modelo de minería de datos mediante una interfaz de línea de comandos (CLI).
4. Analizar los archivos modificados y el contexto del proyecto necesario para identificar
   vulnerabilidades.
5. Reutilizar las etapas de preparación, transformación y procesamiento de datos definidas durante la
   implementación del modelo mediante la metodología SEMMA.
6. Clasificar las vulnerabilidades detectadas según:
   - OWASP Top 10 2025.
   - OWASP API Security Top 10.
7. Generar un reporte estructurado en formato JSON que contenga, como mínimo:
   - Identificador del commit.
   - Identificación del microservicio.
   - Archivo y ubicación del hallazgo.
   - Categoría de la vulnerabilidad.
   - Nivel de severidad estimado.
   - Descripción de la vulnerabilidad.
   - Nivel de confianza del modelo, cuando corresponda.
   - Recomendación de mitigación.
   - Resultado general del análisis.
8. Retornar un código de salida que permita a GitHub Actions determinar si la solicitud de integración
   puede continuar o debe bloquearse.
9. Bloquear la integración cuando el análisis no pueda ejecutarse correctamente.
10. Almacenar los reportes generados como evidencias del análisis de seguridad.

#### 4.3.1. Códigos de salida del modelo

La interfaz de línea de comandos deberá implementar un mecanismo de comunicación con GitHub Actions
mediante códigos de salida que permitan identificar el resultado de la ejecución.

**Tabla 1: Códigos de salida del modelo de minería de datos.**

| Código | Estado | Descripción |
|:---:|---|---|
| 0 | Exitoso | No se detectaron vulnerabilidades bloqueantes. El control de seguridad se registra como exitoso. |
| 1 | Vulnerabilidades | Se detectaron vulnerabilidades que incumplen las políticas de seguridad. El merge deberá bloquearse. |
| 2 | Error de ejecución | El modelo no pudo completar el análisis. El merge deberá bloquearse preventivamente. |

Los códigos definidos en la Tabla 1 deberán utilizarse como mecanismo de control de la ejecución del
pipeline. La ausencia de vulnerabilidades detectadas por el modelo no constituye una garantía
absoluta de seguridad, por lo que el resultado deberá complementarse con las pruebas y controles
definidos para cada etapa de integración.

### 4.4. Automatización mediante GitHub Actions

Se deberán implementar uno o varios archivos de configuración en formato YAML dentro del directorio
`.github/workflows/`, que permitan automatizar los procesos de validación de ramas, análisis de
vulnerabilidades, ejecución de pruebas, generación de reportes y notificación de eventos de
seguridad.

La Figura 6 presenta el flujo de ejecución del pipeline DevSecOps, considerando las decisiones
relacionadas con la validación de ramas, los resultados del modelo de minería de datos y la
autorización de la solicitud de integración.

#### Figura 6: Pipeline DevSecOps para el análisis automatizado de vulnerabilidades y el control de solicitudes de integración

> **Descripción de la figura.** Diagrama de flujo vertical; en la esquina superior derecha, el
> distintivo «GitHub Actions | Dev-Sec-Ops — Pipeline DevSecOps».
>
> 1. **Pull Request** (icono de GitHub).
> 2. **Activar GitHub Actions.**
> 3. **Decisión «¿Ramas permitidas?»**
>    - **No** → «⊘ Flujo de ramas inválido» → **Bloquear merge**.
>    - **Sí** → continúa.
> 4. **Descargar código fuente.**
> 5. **Configurar entorno y dependencias.**
> 6. **Identificar cambios del commit.**
> 7. **Ejecutar modelo de minería de datos.**
> 8. **Generar reporte de seguridad.**
> 9. **Decisión «¿Análisis exitoso?»**
>    - **No** → «Hallazgos o error del análisis» (icono de bicho) → «Notificación por Telegram» →
>      **Bloquear merge**.
>    - **Sí** → continúa.
> 10. **Ejecutar pruebas automatizadas.**
> 11. **Decisión «¿Pruebas exitosas?»**
>     - **No** → «⊗ Pruebas fallidas» → **Bloquear merge**.
>     - **Sí** → continúa.
> 12. **Registrar controles exitosos.**
> 13. **Habilitar merge** (verde).
>
> **Bloquear merge** (caja roja con candado) recibe las tres ramas de fallo. Desde ahí, una flecha
> roja discontinua «Corregir cambios y generar un nuevo commit» regresa al inicio (Pull Request).

Los flujos de trabajo deberán contemplar las siguientes actividades:

1. Identificación del evento que activa el pipeline.
2. Validación de las ramas de origen y destino.
3. Descarga del código fuente del repositorio.
4. Configuración del entorno de ejecución.
5. Instalación de las dependencias requeridas.
6. Identificación de los cambios realizados.
7. Ejecución del modelo de minería de datos.
8. Evaluación de los resultados del análisis.
9. Ejecución de pruebas según la etapa de integración.
10. Generación y almacenamiento de reportes como artefactos de GitHub Actions.
11. Notificación de los resultados mediante Telegram cuando se detecten vulnerabilidades.
12. Registro del estado de las verificaciones automatizadas requeridas para realizar el merge.
13. Bloqueo preventivo de la integración cuando alguno de los controles obligatorios no pueda
    ejecutarse correctamente.

#### 4.4.1. Controles automatizados por etapa

Los controles de integración deberán ejecutarse de manera progresiva, considerando las
características y responsabilidades de cada rama. La Figura 7 presenta los niveles de validación que
deberán implementarse durante la promoción de cambios.

##### Figura 7: Controles progresivos de integración, validación y seguridad aplicados a las ramas principales del repositorio

> **Descripción de la figura.** Tres columnas (recuadros discontinuos) unidas por flechas verdes de
> izquierda a derecha:
>
> | Etapa 1: DEV | Etapa 2: TEST | Etapa 3: MAIN |
> |---|---|---|
> | Compilación del código | Pruebas funcionales | Verificación de resultados |
> | Pruebas unitarias | Pruebas de API | Validación de procedencia |
> | Pruebas de integración | Pruebas de autenticación | Verificación de artefactos |
> | Análisis de vulnerabilidades | Regresiones de seguridad | Control final de seguridad |
> | **↓ ✔ Cambios integrados** | **↓ ✔ Cambios validados** | **↓ Versión estable** |

**Tabla 2: Controles obligatorios según la solicitud de integración.**

| Control | DEV | TEST | MAIN |
|---|:---:|:---:|:---:|
| Validación de ramas | ✓ | ✓ | ✓ |
| Compilación del código fuente | ✓ | ✓ | ✓ |
| Modelo de minería de datos | ✓ | ✓ | ✓ |
| Pruebas unitarias | ✓ | ✓ | ✓ |
| Pruebas de integración | ✓ | ✓ | ✓ |
| Pruebas funcionales | – | ✓ | ✓ |
| Pruebas de API | – | ✓ | ✓ |
| Pruebas de autenticación y autorización | – | ✓ | ✓ |
| Validación final de seguridad | – | – | ✓ |
| Generación de reportes | ✓ | ✓ | ✓ |
| Notificación de vulnerabilidades | ✓ | ✓ | ✓ |

Los controles establecidos en la Tabla 2 representan los requerimientos mínimos que deberán
implementarse en el pipeline. Cada equipo podrá incorporar controles adicionales de acuerdo con las
características de su arquitectura, tecnologías de desarrollo y necesidades de seguridad.

### 4.5. Sistema de notificaciones mediante Telegram

Se deberá configurar un bot de Telegram que permita notificar automáticamente a los integrantes del
equipo cuando una solicitud de integración sea bloqueada debido a la detección de vulnerabilidades.
El mecanismo deberá integrarse directamente con GitHub Actions y utilizar los resultados generados
por el modelo de minería de datos.

La Figura 8 presenta la arquitectura de comunicación entre GitHub Actions, el modelo de minería de
datos, el reporte de vulnerabilidades, Telegram Bot API y los desarrolladores.

#### Figura 8: Arquitectura del sistema automatizado de notificaciones de vulnerabilidades mediante Telegram Bot API

> **Descripción de la figura.** Nueve componentes:
>
> | Componente | Subtítulo |
> |---|---|
> | GitHub Actions | Ejecución del pipeline |
> | Modelo de minería de datos | Detección de vulnerabilidades |
> | Reporte JSON | Resultados del análisis |
> | Evento de seguridad | Vulnerabilidad detectada |
> | Generador de mensajes | Notificación estructurada |
> | GitHub Secrets | Token y Chat ID |
> | Telegram Bot API | Servicio de mensajería |
> | Grupo de Telegram | Equipo de desarrollo |
> | Control fallido | Merge bloqueado |
>
> **Flujo:**
> - GitHub Actions —«Ejecutar CLI»→ Modelo de minería de datos —«Generar reporte»→ Reporte JSON.
> - Reporte JSON —«Hallazgos» (rojo)→ Evento de seguridad.
> - Evento de seguridad —«Activar alerta» (rojo)→ Generador de mensajes.
> - GitHub Secrets —«Credenciales» (naranja, discontinua)→ Generador de mensajes.
> - Generador de mensajes —«Solicitud HTTPS»→ Telegram Bot API —«Enviar mensaje»→ Grupo de Telegram.
> - Evento de seguridad —«Registrar fallo del control obligatorio» (rojo)→ Control fallido (Merge
>   bloqueado).
>
> Es decir: el bloqueo del merge sale **directamente del evento de seguridad**, por un camino
> independiente del envío a Telegram.

La notificación deberá contener, como mínimo:

- Nombre del repositorio.
- Nombre del desarrollador o usuario de GitHub.
- Identificador del commit.
- Número de la solicitud de integración.
- Rama de origen y rama de destino.
- Microservicios afectados.
- Número de vulnerabilidades detectadas.
- Categorías y niveles de severidad.
- Estado de la solicitud de integración.
- Enlace al resultado de GitHub Actions.

#### 4.5.1. Estructura de la notificación

La Figura 9 presenta un ejemplo de la estructura visual e informativa que deberá contener la
notificación generada automáticamente cuando el modelo identifique vulnerabilidades que impidan la
integración de los cambios.

##### Figura 9: Ejemplo ilustrativo de una notificación de seguridad generada mediante Telegram

> **Descripción de la figura.** Tarjeta de mensaje de Telegram:
>
> ```
> ┌──────────────────────────────────────────────────────┐
> │  ✈  Telegram - DevSecOps Security Bot                │
> ├──────────────────────────────────────────────────────┤
> │  ❗ ALERTA DE SEGURIDAD: MERGE BLOQUEADO              │
> │                                                      │
> │  Repositorio:    proyecto-microservicios             │
> │  Desarrollador:  developer01                         │
> │  Pull Request:   #25                                 │
> │  Commit:         a8c42f1                             │
> │  Integración:    feature/login → dev                 │
> │  Microservicio:  user-service                        │
> │  ──────────────────────────────────────────────────  │
> │  🔍 Resultados del análisis                          │
> │  ⚠ Vulnerabilidad 1: Control de acceso deficiente    │  (rojo)
> │  ⚠ Vulnerabilidad 2: Configuración de seguridad      │  (naranja)
> │                      incorrecta                      │
> │  🛡 Total de vulnerabilidades detectadas: 2           │
> │                                                      │
> │  🔒 Estado: Integración rechazada                     │
> │                                                      │
> │  🔗 Consultar reporte en GitHub Actions               │
> └──────────────────────────────────────────────────────┘
> ```
>
> Cada campo va precedido de un icono (GitHub, persona, rama, `</>`, enlace, cubo). La severidad se
> distingue por color: rojo (Vulnerabilidad 1) y naranja (Vulnerabilidad 2).

#### 4.5.2. Protección de credenciales y datos sensibles

Las credenciales y tokens utilizados para la integración con Telegram deberán almacenarse mediante
GitHub Secrets. No se permitirá almacenar credenciales directamente en el código fuente ni divulgar
información sensible en las notificaciones.

Se deberán considerar las siguientes medidas de seguridad:

- Almacenar el token del bot de Telegram mediante una variable denominada `TELEGRAM_BOT_TOKEN`.
- Almacenar el identificador del chat o grupo mediante una variable denominada `TELEGRAM_CHAT_ID`.
- Acceder a las credenciales exclusivamente durante la ejecución autorizada del componente de
  notificaciones.
- Utilizar conexiones HTTPS para la comunicación con Telegram Bot API.
- Evitar la exposición de tokens, contraseñas y credenciales en los registros de ejecución del
  pipeline.
- Limitar los permisos del bot a las operaciones necesarias para el envío de notificaciones.
- Evitar el envío de fragmentos de código fuente que contengan información sensible.
- Restringir el acceso a los reportes de seguridad generados durante la ejecución del pipeline.
- Evitar que código no confiable procedente de una solicitud de integración tenga acceso a las
  credenciales del bot.
- Registrar los errores de comunicación con Telegram sin permitir que estos modifiquen el resultado
  del control de seguridad.
- Garantizar que el bloqueo del merge sea independiente del éxito o fracaso del envío de la
  notificación.

### 4.6. Validación integral de la solución

Cada equipo deberá demostrar el funcionamiento de la arquitectura implementada mediante la ejecución
de escenarios que permitan comprobar la detección de vulnerabilidades, el bloqueo de integraciones
no autorizadas, la protección de ramas y el funcionamiento del mecanismo de notificaciones.

**Tabla 3: Escenarios mínimos de validación de la solución DevSecOps.**

| ID | Escenario | Resultado esperado |
|---|---|---|
| E01 | Solicitud desde feature hacia dev sin hallazgos bloqueantes. | Controles exitosos y merge habilitado. |
| E02 | Solicitud desde feature hacia dev con vulnerabilidades bloqueantes. | Merge bloqueado y notificación enviada. |
| E03 | Solicitud desde feature hacia test. | Integración bloqueada. |
| E04 | Solicitud desde feature hacia main. | Integración bloqueada. |
| E05 | Solicitud desde dev hacia main. | Integración bloqueada. |
| E06 | Solicitud desde dev hacia test con controles exitosos. | Promoción habilitada. |
| E07 | Solicitud desde test hacia main con controles exitosos. | Integración final habilitada. |
| E08 | Fallo durante la ejecución del modelo. | Bloqueo preventivo del merge. |
| E09 | Fallo durante las pruebas automatizadas. | Integración bloqueada. |
| E10 | Corrección de vulnerabilidades y registro de un nuevo commit. | Nueva ejecución del pipeline. |
| E11 | Intento de push directo a una rama protegida. | Operación rechazada. |
| E12 | Fallo en el envío de una notificación mediante Telegram. | Error registrado sin modificar el bloqueo del merge. |

Los resultados obtenidos deberán documentarse mediante reportes, registros de ejecución, evidencias
de las solicitudes de integración y notificaciones generadas. Durante la defensa técnica, cada
integrante del equipo deberá demostrar el funcionamiento de los mecanismos implementados y justificar
las decisiones adoptadas para garantizar la integración continua segura del proyecto.

## 5. Flujo de trabajo

La Figura 10 sintetiza las seis etapas del flujo de trabajo DevSecOps, desde el desarrollo de
funcionalidades en ramas `feature/*` hasta la integración de una versión estable en la rama `main`.

El proceso incorpora controles automatizados de calidad y seguridad, mecanismos de detección y
clasificación de vulnerabilidades, notificaciones mediante Telegram y ciclos de retroalimentación
continua para la corrección de hallazgos, condicionando la promoción de cambios al cumplimiento de
los controles obligatorios establecidos.

#### Figura 10: Flujo de trabajo DevSecOps para el desarrollo, análisis automatizado de seguridad, evaluación, integración y validación de microservicios mediante GitHub Actions

> **Descripción de la figura.** Seis paneles en dos filas.
>
> **Fila superior:**
>
> **1. Etapa 1: Desarrollo de funcionalidades** (icono de desarrollador)
> - Actualizar rama **dev**
> - Crear rama **feature/\***
> - Implementar funcionalidad o corrección
> - Realizar pruebas locales
> - Registrar commit
> - Enviar cambios al repositorio
> - Crear Pull Request: **feature/\* → dev**
>
> → **2. Etapa 2: Análisis automatizado de seguridad** (etiqueta «GitHub Actions»)
> - Validar combinación de ramas
> - Identificar archivos y cambios
> - Ejecutar modelo de minería de datos
> - Detectar y clasificar vulnerabilidades
> - Generar reporte
> - Evaluar políticas de seguridad
> - (iconos de escudo con candado y archivo JSON)
>
> → **3. Etapa 3: Evaluación de resultados** (icono de balanza), con el rombo
> «¿Vulnerabilidades bloqueantes?»:
> - **No → Escenario B: Sin vulnerabilidades** (verde): Análisis exitoso · Habilitar merge ·
>   Incorporar cambios a **dev** · Ejecutar controles de integración.
> - **Sí → Escenario A: Vulnerabilidades detectadas** (rojo): Análisis fallido · Bloquear merge ·
>   Guardar reporte (icono JSON) · Notificar por Telegram (icono Telegram) · Corregir cambios ·
>   Nuevo commit · Reejecutar pipeline.
> - Flecha roja de retorno «Repetir ciclo de corrección (feature/\*)» hacia la Etapa 1.
> - Flecha verde desde el Escenario B hacia la Etapa 4.
>
> **Fila inferior:**
>
> **4. Etapa 4: Integración en dev** (iconos de cubos y escudo)
> - Compilación / construcción
> - Pruebas unitarias
> - Pruebas de integración
> - Verificación entre microservicios
> - Análisis de seguridad del código integrado
> - Pull Request: **dev → test**
>
> → **5. Etapa 5: Validación en test** (icono de lista de verificación)
> - Pruebas funcionales
> - Pruebas de integración
> - Pruebas de endpoints API
> - Pruebas de autenticación y autorización
> - Ejecutar modelo de minería de datos
> - Verificar vulnerabilidades y regresiones
> - Aviso rojo: «⚠ Si falla algún control, no se promueve a main y se corrige nuevamente mediante
>   feature/\*.»
>
> → **6. Etapa 6: Integración en main** (icono de cohete; sello «v1.0.0»)
> - PR desde test → main
> - Verificar rama de origen
> - Controles finales de seguridad
> - Verificar pruebas automatizadas
> - Comprobar políticas de protección de ramas
> - Habilitar merge
> - Registrar versión estable
>
> → **«Versión estable del sistema»** (banda verde final).

### 5.1. Etapa 1: Desarrollo de funcionalidades

1. El desarrollador obtiene una versión actualizada de la rama `dev`.
2. Crea una rama temporal de tipo `feature`.
3. Implementa la funcionalidad, corrección o mejora asignada.
4. Realiza las pruebas locales correspondientes.
5. Registra los cambios mediante un commit.
6. Envía los cambios al repositorio remoto.
7. Genera una solicitud de integración desde `feature/*` hacia `dev`.

### 5.2. Etapa 2: Análisis automatizado de seguridad

Una vez generada la solicitud de integración, GitHub Actions deberá ejecutar automáticamente las
siguientes actividades:

1. Validar que la integración solicitada corresponda a una combinación de ramas permitida.
2. Identificar los archivos y cambios realizados por el desarrollador.
3. Ejecutar el modelo de minería de datos.
4. Detectar y clasificar las vulnerabilidades.
5. Generar el reporte de resultados.
6. Evaluar el cumplimiento de las políticas de seguridad establecidas.

### 5.3. Etapa 3: Evaluación de los resultados

El pipeline deberá gestionar los siguientes escenarios:

#### 5.3.1. Escenario A: Vulnerabilidades detectadas

1. El modelo identifica una o varias vulnerabilidades.
2. GitHub Actions registra el análisis como fallido.
3. Se bloquea la posibilidad de realizar el merge.
4. Se genera y almacena el reporte de vulnerabilidades.
5. Se envía una notificación mediante Telegram.
6. El desarrollador analiza los resultados y realiza las correcciones correspondientes.
7. El desarrollador genera un nuevo commit.
8. El pipeline se ejecuta nuevamente sobre la solicitud de integración actualizada.

#### 5.3.2. Escenario B: Sin vulnerabilidades detectadas

1. El modelo no identifica vulnerabilidades bloqueantes.
2. GitHub Actions registra el análisis como exitoso.
3. Se habilita el merge, siempre que se cumplan los demás controles requeridos.
4. Los cambios se incorporan a la rama `dev`.
5. Se ejecutan los controles de integración correspondientes.

### 5.4. Etapa 4: Integración en la rama dev

Una vez incorporados los cambios a la rama `dev`, se deberán ejecutar los siguientes controles:

- Compilación o construcción de los microservicios.
- Ejecución de pruebas unitarias.
- Ejecución de pruebas de integración.
- Verificación de la comunicación entre microservicios.
- Análisis de seguridad del código integrado.

Cuando los resultados sean satisfactorios, se deberá generar una solicitud de integración desde la
rama `dev` hacia la rama `test`.

### 5.5. Etapa 5: Validación en la rama test

En esta etapa se deberán ejecutar controles que permitan verificar el comportamiento del sistema
integrado.

- Pruebas funcionales.
- Pruebas de integración entre microservicios.
- Pruebas de los endpoints de las API.
- Pruebas de autenticación y autorización.
- Ejecución del modelo de minería de datos.
- Verificación de vulnerabilidades y regresiones de seguridad.

Si alguno de los controles falla, se deberá impedir la promoción de los cambios hacia la rama `main`.

Las correcciones deberán incorporarse nuevamente mediante una rama `feature`, respetando el flujo
establecido.

### 5.6. Etapa 6: Integración en la rama main

Una vez superadas las pruebas en la rama `test`, se deberá generar una solicitud de integración hacia
la rama `main`.

Antes de realizar el merge definitivo, se deberá:

1. Verificar que la rama de origen sea exclusivamente `test`.
2. Ejecutar los controles finales de seguridad.
3. Verificar el resultado de las pruebas automatizadas.
4. Comprobar el cumplimiento de las políticas de protección de ramas.
5. Habilitar la integración cuando todos los controles obligatorios sean satisfactorios.
6. Registrar la versión estable del sistema.

## 6. Entregables

Cada equipo deberá presentar los siguientes artefactos:

1. Enlace al repositorio de GitHub con el código fuente del proyecto.
2. Código fuente y archivos necesarios para la ejecución del modelo de minería de datos.
3. Archivos YAML correspondientes a los flujos de trabajo de GitHub Actions.
4. Configuración de las políticas de protección de las ramas.
5. Diagrama de arquitectura de la solución implementada.
6. Documentación técnica mediante un archivo `README.md`, que describa la instalación, configuración
   y ejecución de la solución.
7. Reportes generados por el modelo de minería de datos.
8. Evidencias de las notificaciones generadas mediante Telegram.
9. Evidencias de la ejecución de los siguientes escenarios:
   - Integración exitosa de una rama `feature` hacia `dev`.
   - Bloqueo de una integración por detección de vulnerabilidades.
   - Corrección de vulnerabilidades y nueva ejecución del pipeline.
   - Integración exitosa desde `dev` hacia `test`.
   - Integración exitosa desde `test` hacia `main`.
   - Bloqueo de una integración desde `feature` hacia `test`.
   - Bloqueo de una integración desde `feature` hacia `main`.
   - Bloqueo de una integración desde `dev` hacia `main`.
   - Bloqueo de una integración ante un fallo en la ejecución del modelo.

## 7. Fecha de entrega y criterios de evaluación

### 7.1. Fecha de entrega

- **Fecha:** 15/12/2026.
- **Horario:** Durante el horario de clases.
- **Modalidad:** Entrega grupal y defensa técnica individual.
- **Calificación:** 20 puntos.

### 7.2. Criterios de evaluación

La calificación de la actividad se distribuirá en dos componentes: entrega de la solución
tecnológica (50 %) y defensa técnica (50 %).

#### 7.2.1. Entrega de la solución tecnológica (50 %)

Se evaluará el cumplimiento de los requerimientos funcionales y técnicos, la calidad de la
implementación, la automatización del pipeline, la integración del modelo de minería de datos y las
evidencias de funcionamiento.

**Tabla 4: Criterios de evaluación de la entrega.**

| Criterio de evaluación | Peso | Puntos |
|---|:---:|:---:|
| Arquitectura de la solución y organización del repositorio | 5 % | 1.00 |
| Gestión, protección y validación del flujo de ramas | 10 % | 2.00 |
| Integración del modelo de minería de datos y clasificación de vulnerabilidades | 10 % | 2.00 |
| Implementación y automatización del pipeline mediante GitHub Actions | 10 % | 2.00 |
| Implementación del sistema de notificaciones mediante Telegram | 5 % | 1.00 |
| Validación de escenarios y evidencias de funcionamiento | 5 % | 1.00 |
| Calidad de la documentación técnica y organización de los entregables | 5 % | 1.00 |
| **Total** | **50 %** | **10.00** |

#### 7.2.2. Defensa técnica (50 %)

Cada integrante del equipo deberá demostrar el dominio conceptual y práctico de la solución
desarrollada. Durante la defensa, el docente podrá solicitar la ejecución de escenarios específicos,
modificaciones en el código fuente y explicaciones sobre las decisiones técnicas adoptadas.

**Tabla 5: Criterios de evaluación de la defensa técnica.**

| Criterio de evaluación | Peso | Puntos |
|---|:---:|:---:|
| Dominio conceptual de DevSecOps, integración continua y desarrollo seguro | 5 % | 1.00 |
| Explicación de la arquitectura y del flujo de integración entre ramas | 10 % | 2.00 |
| Dominio del modelo de minería de datos y clasificación de vulnerabilidades | 10 % | 2.00 |
| Explicación y modificación de los flujos de trabajo de GitHub Actions | 10 % | 2.00 |
| Demostración práctica de escenarios de integración exitosa y bloqueada | 10 % | 2.00 |
| Capacidad de argumentación y resolución de problemas técnicos | 5 % | 1.00 |
| **Total** | **50 %** | **10.00** |

### 7.3. Resumen de la evaluación

**Tabla 6: Distribución de la calificación final.**

| Componente | Porcentaje | Puntos |
|---|:---:|:---:|
| Entrega de la solución tecnológica | 50 % | 10.00 |
| Defensa técnica individual | 50 % | 10.00 |
| **Total** | **100 %** | **20.00** |

### 7.4. Consideraciones generales

- Todos los integrantes deberán participar activamente en el desarrollo de la solución.
- La participación deberá evidenciarse mediante commits y solicitudes de integración registradas en
  GitHub.
- La defensa técnica será evaluada de manera individual, independientemente de la calificación
  obtenida en la entrega grupal.
- No se considerará suficiente la presentación de capturas de pantalla sin una demostración funcional
  de la solución.
- La detección automatizada de vulnerabilidades no garantiza la ausencia absoluta de problemas de
  seguridad; por tanto, deberá complementarse con pruebas y controles adicionales.
- El incumplimiento del flujo obligatorio de ramas se considerará un incumplimiento de uno de los
  requerimientos fundamentales de la actividad.
- Durante la defensa, los estudiantes deberán demostrar que el sistema impide realizar un merge
  cuando se detectan vulnerabilidades bloqueantes, cuando falla el análisis o cuando se intenta
  omitir una etapa del proceso de integración.

---

## Anexo: lista de verificación derivada del enunciado

> Esta sección **no es parte del enunciado original**. Es una lista de control elaborada por el
> equipo a partir de las secciones anteriores, para marcar el avance. Cada ítem indica la sección de
> origen.

### Repositorio y ramas (4.2)
- [ ] Ramas `dev`, `test`, `main` creadas y protegidas.
- [ ] Push directo prohibido a `dev`, `test`, `main` (política 1; escenario E11).
- [ ] Integración solo por Pull Request (política 2).
- [ ] Controles de seguridad obligatorios como *required status checks* (políticas 3 y 7).
- [ ] Validación automática de rama origen/destino (política 4; E03, E04, E05).
- [ ] Nadie puede omitir controles ni etapas, incluido el administrador (políticas 5 y 6).
- [ ] Re-ejecución de controles con cada nuevo commit en el PR (política 8; E10).
- [ ] Archivos del pipeline y del modelo protegidos contra cambios no autorizados (política 9).
- [ ] Cada integrante trabaja en su propia rama `feature/*` creada desde `dev`.

### Modelo de minería de datos (4.3)
- [ ] Identifica archivos modificados con `git diff` (req. 1, 2).
- [ ] Se ejecuta por CLI (req. 3).
- [ ] Analiza archivos modificados más el contexto del proyecto (req. 4).
- [ ] Reutiliza el preprocesamiento SEMMA (req. 5).
- [ ] Clasifica en OWASP Top 10 2025 y OWASP API Security Top 10 (req. 6).
- [ ] JSON con: commit, microservicio, archivo y ubicación, categoría, severidad, descripción,
      confianza, recomendación, resultado general (req. 7).
- [ ] Códigos de salida 0 / 1 / 2 (req. 8; Tabla 1).
- [ ] Bloqueo cuando el análisis falla (req. 9; E08).
- [ ] Reportes almacenados como evidencia (req. 10).

### GitHub Actions (4.4)
- [ ] YAML en `.github/workflows/` cubriendo las 13 actividades.
- [ ] Controles por etapa según la Tabla 2 (DEV / TEST / MAIN).
- [ ] Reportes subidos como artefactos.
- [ ] Bloqueo preventivo si un control no puede ejecutarse.

### Telegram (4.5)
- [ ] Bot creado; secretos `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` en GitHub Secrets.
- [ ] Mensaje con los 10 campos mínimos (repositorio, desarrollador, commit, PR, ramas,
      microservicios, número de vulnerabilidades, categorías y severidades, estado, enlace).
- [ ] Credenciales solo en el componente de notificación; nunca accesibles al código del PR.
- [ ] HTTPS; sin tokens en logs; sin código sensible en los mensajes.
- [ ] Bot con permisos mínimos.
- [ ] Fallo de Telegram registrado sin alterar el bloqueo (E12).

### Proyecto de microservicios
- [ ] Proyecto basado en microservicios con comunicación entre servicios.
- [ ] Pruebas unitarias, de integración, funcionales, de API y de autenticación/autorización.

### Escenarios (4.6)
- [ ] E01 · [ ] E02 · [ ] E03 · [ ] E04 · [ ] E05 · [ ] E06
- [ ] E07 · [ ] E08 · [ ] E09 · [ ] E10 · [ ] E11 · [ ] E12

### Entregables (6)
- [ ] Enlace al repositorio.
- [ ] Código y archivos del modelo.
- [ ] YAML de los workflows.
- [ ] Configuración de protección de ramas (exportada o documentada).
- [ ] Diagrama de arquitectura.
- [ ] `README.md` con instalación, configuración y ejecución.
- [ ] Reportes del modelo.
- [ ] Evidencias de Telegram.
- [ ] Evidencias de los escenarios.
