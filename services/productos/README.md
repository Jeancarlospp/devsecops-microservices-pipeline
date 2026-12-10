# Microservicio `productos`

Catálogo de productos y control de stock. Tarea **T2.2** (`docs/PLAN.md`).

- **Stack:** Python 3.12 · FastAPI · SQLAlchemy (SQLite) · Pydantic · PyJWT · pytest + httpx2 · ruff.
- **Puerto:** 8000.
- **Endpoints:** `GET /productos`, `GET /productos/{id}`, `POST`/`PUT`/`DELETE /productos` (solo `admin`),
  `POST /productos/{id}/reservar` (solo `cliente`), `GET /health`
  (detalle en [`docs/API.md`](../../docs/API.md#3-productos-puerto-8000)).

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PORT` | no (8000) | Puerto HTTP. |
| `JWT_SECRET` | sí | Validación HS256 del JWT; mínimo 32 caracteres (el mismo que usa `auth`). |
| `DB_PATH` | no | Archivo SQLite; en docker, `/app/data/productos.db`. Sin ella, la base es en memoria. |

Si falta `JWT_SECRET` o una variable no es válida, el servicio no arranca y enumera los problemas sin mostrar los
valores.

## Uso

Desde la raíz del repositorio (`scripts/check.py` usa el `.venv` de esta carpeta si existe):

```bash
uv venv --python 3.12 services/productos/.venv
uv pip install --python services/productos/.venv -e "services/productos[dev]"
cd services/productos
.venv/bin/ruff check . && .venv/bin/ruff format --check .      # Windows: .venv\Scripts\ruff
.venv/bin/python -m pytest                                     # o por tipo: pytest tests/unit, tests/api...
JWT_SECRET=... .venv/bin/python -m app                         # servidor en el puerto 8000
```

Con docker, desde la raíz: `docker compose up --build productos`. Las dependencias de la imagen salen de
`requirements.txt` (versiones exactas, incluidas las transitivas); si cambias `pyproject.toml`, regenéralo con el comando de su cabecera.

## Estructura

```
app/
  __main__.py          arranque (python -m app): valida el entorno y levanta uvicorn
  configuracion.py     validación de variables de entorno
  main.py              crear_app: rutas, motor SQLite y respuestas 400 / 404 / 409
  base_datos.py        modelo SQLAlchemy (precio en centavos enteros)
  repositorio.py       consultas y reserva atómica de stock
  esquemas.py          Pydantic de entrada (estricto, sin campos extra) y de salida
  seguridad.py         validación del JWT y dependencias SoloAdmin / SoloCliente
  rutas.py             endpoints de /productos
tests/
  unit/                configuración, repositorio y validación del JWT
  integration/         SQLite en disco: persistencia y reservas simultáneas
  api/                 consulta, administración, reserva y health
  auth/                401 sin token válido y 403 por rol
```

## Seguridad

- Consultas parametrizadas con SQLAlchemy; la reserva descuenta el stock en una sola sentencia `UPDATE ... WHERE
  stock >= cantidad`, así dos reservas simultáneas nunca dejan stock negativo.
- JWT solo HS256 con `exp`, `sub`, `email` y `rol` obligatorios; el esquema `Bearer` no distingue mayúsculas.
- Entradas con Pydantic estricto: campos extra, tipos incorrectos o valores fuera de rango → `400`, sin devolver los
  valores recibidos. Sin `/docs` ni `/openapi.json` en ejecución.
- Cabeceras de seguridad en todas las respuestas (equivalentes a helmet en `auth`); ids sin reutilizar
  (`AUTOINCREMENT`), así un pedido nunca apunta a otro producto tras un borrado.
- La imagen corre como usuario sin privilegios y no envía la cabecera `server` de uvicorn.
