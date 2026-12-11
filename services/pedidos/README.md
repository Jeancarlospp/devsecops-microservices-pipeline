# Microservicio `pedidos`

Servicio Express que consulta el precio, reserva stock en `productos` con el JWT del cliente y
guarda el pedido confirmado en SQLite. El precio se conserva en el pedido aunque cambie en el catálogo.

| Ruta | Acceso |
|---|---|
| `GET /health` | Público. Docker Compose verifica esta ruta. |
| `POST /pedidos` | Cliente autenticado. Recibe `producto_id` y `cantidad`. |
| `GET /pedidos` | El cliente lista sus pedidos y el administrador lista todos. |
| `GET /pedidos/{id}` | Dueño o administrador. Un pedido ajeno responde 404. |

El [contrato de API](../../docs/API.md#4-pedidos-puerto-3002) define los cuerpos y estados de respuesta.

## Configuración

| Variable | Uso |
|---|---|
| `JWT_SECRET` | Obligatoria. Secreto HS256 compartido con `auth` y `productos`, mínimo 32 caracteres. |
| `PRODUCTOS_URL` | Obligatoria. URL HTTP(S) de `productos`. Compose usa `http://productos:8000`. |
| `PORT` | Opcional. Puerto HTTP, 3002 por defecto. |
| `DB_PATH` | Opcional. SQLite en memoria por defecto. Compose usa `/app/data/pedidos.db` en un volumen. |

## Ejecución y pruebas

Desde la raíz, prepara un `.env` propio a partir de `.env.example` y ejecuta
`docker compose up --build`. El servicio estará en `http://127.0.0.1:3002`.

Para ejecutar las pruebas locales con Node.js y npm, entra a `services/pedidos/` y ejecuta:

```bash
npm ci
npm test
npm run lint
npm run format:check
```

Las suites también se ejecutan por separado con `test:unit`, `test:integration`, `test:api` y
`test:auth`. Las pruebas HTTP de integración simulan `productos` con nock.
