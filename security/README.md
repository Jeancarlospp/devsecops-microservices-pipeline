# Motor de análisis: vulnminer

Modelo de minería de datos (metodología **SEMMA**) que detecta y clasifica posibles vulnerabilidades en
código de microservicios según **OWASP Top 10:2025** y **OWASP API Security Top 10:2023**. Es el componente
«Modelo de minería de datos» de las Figuras 2, 5 y 8 del enunciado.

## Procedencia

| Dato | Valor |
|---|---|
| Repositorio de origen | [`Jeancarlospp/Clasificador_vulnerabilidades`](https://github.com/Jeancarlospp/Clasificador_vulnerabilidades) (Laboratorio 1) |
| Commit de origen | `90597b2` |
| Modelo | `vulnminer/modelos/vulnminer.joblib` |
| Huella SHA256 | `vulnminer/modelos/vulnminer.joblib.sha256` |
| Versión de entrenamiento | Python 3.12 · scikit-learn 1.9.1 |

Aquí solo está el **paquete de ejecución**. Los datos, notebooks SEMMA, scripts de entrenamiento y el informe
siguen en el repositorio del laboratorio. Al incorporarlo se aplicó el formato y las reglas de calidad de este
proyecto, sin cambiar su comportamiento: los reportes generados son idénticos a los del motor original.

## Cómo reutiliza SEMMA (requisito 4.3.5 del enunciado)

El archivo `.joblib` contiene el modelo **ya ajustado**, incluidas las transformaciones de la etapa *Modify*:

- segmentación del código en unidades (`segmentacion.py`);
- normalización léxica (`lexico.py`);
- TF-IDF de tokens y de caracteres, más 149 características de seguridad (`caracteristicas.py`);
- detector (SVM lineal calibrada), clasificador de categorías OWASP y de CWE, y combinación con la evidencia
  estática (`modelo.py`);
- estimación de severidad (`severidad.py`) y catálogo OWASP con recomendaciones (`catalogo.py`).

En el pipeline no se reentrena nada: se cargan exactamente las mismas transformaciones que se evaluaron en el
Laboratorio 1.

## Instalación (Python 3.12)

Desde la raíz del repositorio:

```bash
uv venv --python 3.12 security/.venv
uv pip install --python security/.venv -r security/requirements-dev.txt
```

## Uso

Se ejecuta desde la carpeta `security/`:

```bash
cd security
.venv/bin/python -m vulnminer info                         # modelo, métricas y umbrales
.venv/bin/python -m vulnminer scan ../services --format json --output ../reportes
.venv/bin/python -m vulnminer scan ../services --base origin/dev   # solo archivos modificados (git diff)
.venv/bin/python -m vulnminer fragmento archivo.py         # analiza un fragmento suelto
```

En Windows usa `.venv\Scripts\python` en lugar de `.venv/bin/python`.

Con `--base <ref>` se analizan solo los archivos añadidos, copiados, modificados o renombrados en
`git diff <ref>...HEAD` (los cambios propios de la rama, aunque la base haya avanzado), pero el proyecto se
recorre completo para conocer a qué microservicio pertenece cada archivo y con qué tecnologías está hecho.
Si ningún archivo modificado es de un tipo soportado, termina con 0 y la nota «sin cambios analizables».
Solo se ven los cambios con commit; una referencia inexistente termina con 2.

Interfaz que usan `scripts/check.py` y el pipeline:

```bash
python -m vulnminer scan ../services --base origin/dev --fail-on cualquiera --output ../reportes -q
```

`--fail-on` fija la severidad mínima que bloquea el merge: `cualquiera` (por defecto, acordado por el equipo: todo
hallazgo bloquea), `baja`, `media`, `alta` o `critica`. Los hallazgos por debajo de esa severidad aparecen en el
reporte con `bloqueante: false` y no cambian el resultado.

| Código de salida | Significado (Tabla 1 del enunciado) |
|---|---|
| 0 | Sin vulnerabilidades bloqueantes |
| 1 | Vulnerabilidades que incumplen la política: el merge se bloquea |
| 2 | Error de ejecución (incluido un modelo alterado o sin huella): el merge se bloquea preventivamente |

## Reporte JSON

`scan` escribe `analisis.json` en la carpeta de `--output`, también cuando el análisis falla (en ese caso siempre en
JSON, sin importar `--format`). Antes de escribir borra los reportes de una ejecución anterior. Su estructura está
definida en [`esquema-reporte.json`](esquema-reporte.json) (JSON Schema 2020-12).

- **Integración:** `commit`, `pull_request`, `rama_origen`, `rama_destino`. En GitHub Actions se toman del evento
  del Pull Request (`GITHUB_EVENT_PATH`); fuera de Actions, de git: `pull_request` queda en `null` y
  `rama_destino` es la rama de `--base` (`null` si `--base` es un commit y no una rama).
- **Decisión:** `resultado_general` (`APROBADO`, `RECHAZADO` o `ERROR`, igual que el código de salida 0, 1 o 2),
  `politica`, `total_hallazgos` y `hallazgos_bloqueantes` (cada hallazgo indica además si es `bloqueante`).
  Con `ERROR`, el reporte trae además `error` con el motivo.
- **Hallazgos:** `microservicio`, `archivo`, `linea`, `categoria` (la principal entre OWASP Top 10:2025 y
  API Security Top 10:2023, o «pendiente de revisión»), `severidad`, `descripcion`, `confianza`,
  `recomendacion`, más las listas completas `owasp_top10` y `owasp_api`, la CWE y la evidencia.
- **Resumen:** totales por severidad, por microservicio y por categoría (las severidades y los microservicios
  aparecen aunque estén en 0).

## Verificar la integridad del modelo

El motor compara el SHA256 del modelo con `vulnminer.joblib.sha256` **antes** de cargarlo (joblib usa pickle, que
puede ejecutar código al deserializar), y carga exactamente los bytes que verificó. Termina con código 2 sin
cargarlo si falta el archivo («no tiene huella registrada»), si no contiene un SHA256 («no es un SHA256 válido») o
si no coincide («modelo alterado»). `ModeloVulnminer.guardar` escribe la huella junto al modelo al reentrenarlo.
Para comprobarlo a mano:

```bash
cd security/vulnminer/modelos
sha256sum -c vulnminer.joblib.sha256        # Windows: certutil -hashfile vulnminer.joblib SHA256
```

## Pruebas

```bash
security/.venv/bin/python -m pytest -q security/tests
```

`security/tests/fixtures/` contiene código **vulnerable a propósito** para comprobar la clasificación. Está
excluido de ruff y, por estar dentro de `tests/`, el motor no lo analiza cuando escanea un proyecto.

## Limitaciones conocidas

- El análisis es por unidad de código (función o bloque) y no sigue el flujo de datos entre funciones ni
  entre archivos.
- Las categorías A01, A06, A09, API1, API5, API6 y API9 dependen de la lógica de negocio: el reporte las
  marca para verificación manual o dinámica.
- Que no haya hallazgos no garantiza ausencia de vulnerabilidades (enunciado, 4.3.1): por eso el pipeline
  lo complementa con las pruebas de cada etapa.
