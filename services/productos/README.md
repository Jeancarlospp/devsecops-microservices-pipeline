# Microservicio `productos`

Catálogo de productos y control de stock. Tarea **T2.2** (`docs/PLAN.md`).

- **Stack:** Python 3.12 · FastAPI · SQLAlchemy · Pydantic · pytest + httpx · ruff.
- **Puerto:** 8000.
- **Endpoints:** `GET /productos`, `GET /productos/{id}`, `POST`/`PUT`/`DELETE /productos` (solo `admin`),
  `POST /productos/{id}/reservar`, `GET /health` (detalle en [`docs/API.md`](../../docs/API.md#3-productos-puerto-8000)).

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PORT` | no (8000) | Puerto HTTP. |
| `JWT_SECRET` | sí | Validación HS256 del JWT; mínimo 32 caracteres. |
| `DB_PATH` | no | Archivo SQLite; en docker, `/app/data/productos.db`. |

## Estructura prevista

```
app/                 código del servicio
tests/unit/          pytest tests/unit
tests/integration/   pytest tests/integration
tests/api/           pytest tests/api
tests/auth/          pytest tests/auth
pyproject.toml       dependencias y extra [dev]
Dockerfile
```

Entorno local (desde la raíz del repositorio):

```bash
uv venv --python 3.12 services/productos/.venv
uv pip install --python services/productos/.venv -e "services/productos[dev]"
```

Lint y formato: `ruff check` y `ruff format --check`.
