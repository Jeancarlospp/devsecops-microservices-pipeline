# Microservicio `auth`

Registro de usuarios, login y emisión del JWT que usan los demás servicios. Tarea **T2.1** (`docs/PLAN.md`).

- **Stack:** TypeScript · NestJS · jest + supertest · bcrypt.
- **Puerto:** 3001.
- **Endpoints:** `POST /auth/registro`, `POST /auth/login`, `GET /auth/perfil`, `GET /health`
  (detalle en [`docs/API.md`](../../docs/API.md#2-auth-puerto-3001)).

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PORT` | no (3001) | Puerto HTTP. |
| `JWT_SECRET` | sí | Firma HS256 del JWT; mínimo 32 caracteres. |
| `ADMIN_EMAIL` | sí | Correo del administrador inicial. |
| `ADMIN_PASSWORD` | sí | Contraseña del administrador inicial, mínimo 12 caracteres (se guarda con bcrypt). |
| `DB_PATH` | no | Archivo SQLite; en docker, `/app/data/auth.db`. |

## Estructura prevista

```
src/                 código del servicio
test/unit/           npm run test:unit
test/integration/    npm run test:integration
test/api/            npm run test:api
test/auth/           npm run test:auth
Dockerfile
```

Scripts obligatorios: `lint`, `format:check`, `test`, `test:unit`, `test:integration`, `test:api`, `test:auth`.
