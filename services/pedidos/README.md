# Microservicio `pedidos`

Pedidos de los clientes. Para crear un pedido consulta el producto y reserva stock en `productos` reenviando el token
del usuario. Tarea **T2.3** (`docs/PLAN.md`).

- **Stack:** JavaScript · Express · jest + supertest + nock · eslint + prettier.
- **Puerto:** 3002.
- **Endpoints:** `POST /pedidos` (solo `cliente`), `GET /pedidos`, `GET /pedidos/{id}` (dueño o `admin`),
  `GET /health` (detalle en [`docs/API.md`](../../docs/API.md#4-pedidos-puerto-3002)).

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PORT` | no (3002) | Puerto HTTP. |
| `JWT_SECRET` | sí | Validación HS256 del JWT; mínimo 32 caracteres. |
| `PRODUCTOS_URL` | sí | URL base de `productos`; en docker, `http://productos:8000`. |
| `DB_PATH` | no | Archivo SQLite; en docker, `/app/data/pedidos.db`. |

## Estructura prevista

```
src/                 código del servicio
test/unit/           npm run test:unit
test/integration/    npm run test:integration (productos simulado con nock)
test/api/            npm run test:api
test/auth/           npm run test:auth (incluye BOLA: pedido ajeno → 404)
Dockerfile
```

Scripts obligatorios: `lint`, `format:check`, `test`, `test:unit`, `test:integration`, `test:api`, `test:auth`.
