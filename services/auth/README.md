# Microservicio `auth`

Registro de usuarios, login y emisión del JWT que usan los demás servicios. Tarea **T2.1** (`docs/PLAN.md`).

- **Stack:** TypeScript · NestJS 11 · SQLite (better-sqlite3) · bcrypt · jest + supertest.
- **Puerto:** 3001.
- **Endpoints:** `POST /auth/registro`, `POST /auth/login`, `GET /auth/perfil`, `GET /health`
  (detalle en [`docs/API.md`](../../docs/API.md#2-auth-puerto-3001)).

## Variables de entorno

| Variable | Obligatoria | Uso |
|---|---|---|
| `PORT` | no (3001) | Puerto HTTP. |
| `JWT_SECRET` | sí | Firma HS256 del JWT; mínimo 32 caracteres. |
| `ADMIN_EMAIL` | sí | Correo del administrador inicial. |
| `ADMIN_PASSWORD` | sí | Contraseña del administrador inicial, al menos 12 caracteres y no más de 72 bytes (se guarda con bcrypt). |
| `DB_PATH` | no | Archivo SQLite; en docker, `/app/data/auth.db`. Sin ella, la base es en memoria. |

Si falta una variable obligatoria o no es válida, el servicio no arranca y enumera los problemas sin mostrar los
valores. El admin se crea solo la primera vez: cambiar `ADMIN_PASSWORD` después no cambia la contraseña guardada
(para eso hay que borrar el volumen `auth-datos`).

## Uso

```bash
npm ci                    # npm ≥ 11 solo ejecuta los scripts de instalación aprobados en "allowScripts";
                          # el Dockerfile lo garantiza con --ignore-scripts + npm rebuild de esos módulos
npm run lint && npm run format:check
npm test                  # todas las pruebas; o por tipo: test:unit, test:integration, test:api, test:auth
npm run build && JWT_SECRET=... ADMIN_EMAIL=... ADMIN_PASSWORD=... npm start
```

Con docker, desde la raíz del repositorio: `docker compose up --build auth`.

## Estructura

```
src/
  main.ts                 arranque: valida el entorno y levanta la app
  configuracion.ts        validación de variables de entorno
  configurar-app.ts       helmet y ValidationPipe (lo comparten main.ts y las pruebas)
  auth/                   controlador, DTO, emisión y verificación del JWT, guardas de JWT y de rol
  usuarios/               repositorio SQLite, servicio de usuarios y admin inicial
test/
  unit/                   configuración, servicio de usuarios, JWT
  integration/            repositorio y admin inicial con SQLite en disco
  api/                    registro, login, health, cabeceras y límite de peticiones (supertest)
  auth/                   401 con tokens inválidos y 403 por rol
```

## Seguridad

- Contraseñas con bcrypt (costo 12); una contraseña de más de 72 bytes se rechaza en lugar de truncarse.
- El login tarda lo mismo si el correo no existe (compara contra un hash de relleno) y responde el mismo `401`.
- JWT solo HS256; se exigen `sub`, `email`, `rol` y `exp` (ver `docs/API.md`, sección 1.1).
- Límite de 20 peticiones por minuto y por IP en login y en registro (`429`). Las pruebas e2e deben quedar
  por debajo de ese número por ejecución o esperar un minuto.
- helmet, consultas SQL parametrizadas y `ValidationPipe` con `whitelist`.
