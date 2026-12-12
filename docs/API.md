# Contrato de API entre microservicios

Contrato que implementan `auth` (T2.1), `productos` (T2.2) y `pedidos` (T2.3), y que verifican las pruebas e2e
(T2.4). Cualquier cambio a este archivo se acuerda en el equipo y lo aprueba Jeancarlo **antes** de programarlo.
Las decisiones y su justificación están en `docs/PLAN.md` (T2.0).

## 1. Reglas comunes

| Servicio | Puerto | Responsabilidad |
|---|---|---|
| `auth` | 3001 | Usuarios, contraseñas y emisión del JWT. |
| `productos` | 8000 | Catálogo y stock. |
| `pedidos` | 3002 | Pedidos de los clientes; consulta y reserva stock en `productos`. |

- Cuerpos en JSON (`Content-Type: application/json`), texto en UTF-8. Fechas en ISO 8601 (UTC).
- Los identificadores son enteros positivos. Los precios son números con 2 decimales.
- Cada servicio expone `GET /health` → `200 {"estado": "ok"}`, sin autenticación (lo usan docker y el pipeline).
- Un `{id}` en la ruta que no sea un entero positivo → `400` (en todos los servicios).
- Sin CORS: no hay frontend, solo comunicación entre servicios y clientes HTTP.

### 1.1 JWT

- Lo emite `auth` y lo validan los tres servicios con el mismo secreto `JWT_SECRET` (variable de entorno,
  mínimo 32 caracteres; sin ella el servicio no arranca).
- Algoritmo **HS256**. Se rechaza cualquier otro algoritmo, incluido `none`.
- Claims obligatorios:

  | Claim | Tipo | Contenido |
  |---|---|---|
  | `sub` | string | id del usuario (entero en texto, p. ej. `"7"`) |
  | `email` | string | correo del usuario |
  | `rol` | string | `admin` o `cliente` |
  | `exp` | número | expiración (Unix); el token dura **15 minutos** |

- Se envía en la cabecera `Authorization: Bearer <token>` (el esquema `Bearer` no distingue mayúsculas). Un token ausente, mal formado, con firma inválida,
  expirado, sin alguno de los claims obligatorios (`exp` incluido: se exige explícitamente, porque las librerías
  aceptan por defecto tokens sin expiración), con `sub` que no sea un entero en texto o con un `rol` desconocido
  → **401**.

### 1.2 Roles

| Rol | Cómo se obtiene | Puede |
|---|---|---|
| `cliente` | `POST /auth/registro` | ver el catálogo, reservar stock, crear y ver **sus** pedidos |
| `admin` | se crea al arrancar `auth` desde `ADMIN_EMAIL` y `ADMIN_PASSWORD` | administrar productos y ver todos los pedidos |

El registro **siempre** crea un `cliente`; si el cuerpo trae `rol`, se ignora. `auth` no arranca si
`ADMIN_PASSWORD` falta o tiene menos de 12 caracteres.

### 1.3 Códigos de respuesta y errores

| Código | Cuándo |
|---|---|
| 200 / 201 / 204 | Éxito (consulta / creación / borrado). |
| 400 | Entrada inválida: campo faltante, tipo o rango incorrecto, campos no permitidos. En `productos` (FastAPI) se devuelve 400 en lugar del 422 por defecto. |
| 401 | Sin token o token inválido (ver 1.1), o credenciales de login incorrectas. |
| 403 | Token válido pero rol sin permiso para la operación. |
| 404 | Recurso inexistente **o de otro usuario** (pedidos: así no se revela que existe). |
| 409 | Conflicto de negocio: correo ya registrado, stock insuficiente. |
| 429 | Más de 20 peticiones por minuto desde la misma IP a `POST /auth/login` o `POST /auth/registro`. |
| 500 | Error interno inesperado (sin detalles en la respuesta; se registra en el log del servicio). |
| 503 | `pedidos` no pudo completar la operación con `productos` (ver `POST /pedidos`). |

El contrato garantiza los **códigos**; el cuerpo de un error usa el formato de cada framework y nunca incluye trazas,
consultas SQL, rutas internas ni secretos.

## 2. `auth` (puerto 3001)

### `POST /auth/registro`

```json
{ "email": "ana@correo.com", "password": "una-clave-segura" }
```

- `email`: correo válido, máx. 254 caracteres. `password`: mínimo 8 caracteres y máximo 72 bytes en
  UTF-8 (límite de bcrypt: 72 caracteres sin tildes ni ñ; una más larga se rechaza en lugar de truncarse).
- `201` → `{ "id": 7, "email": "ana@correo.com", "rol": "cliente" }` (nunca devuelve la contraseña ni su hash).
- `400` entrada inválida · `409` correo ya registrado.

### `POST /auth/login`

```json
{ "email": "ana@correo.com", "password": "una-clave-segura" }
```

- `200` → `{ "access_token": "<jwt>", "token_type": "Bearer", "expires_in": 900 }`
- `401` con el mismo mensaje si el correo no existe o la contraseña no coincide · `400` si falta un campo o la
  contraseña supera 72 bytes · `429` demasiados intentos.
- Si el correo no existe, se compara igualmente contra un hash bcrypt de relleno: el tiempo de respuesta no revela
  qué correos están registrados.

### `GET /auth/perfil` — requiere token

- `200` → `{ "id": 7, "email": "ana@correo.com", "rol": "cliente" }` · `401`.

## 3. `productos` (puerto 8000)

Producto:

```json
{ "id": 3, "nombre": "Teclado", "descripcion": "Mecánico, USB", "precio": 45.5, "stock": 12 }
```

| Campo | Regla |
|---|---|
| `nombre` | texto de 1 a 100 caracteres |
| `descripcion` | texto de 0 a 500 caracteres |
| `precio` | número > 0, con 2 decimales como máximo |
| `stock` | entero ≥ 0 |

| Método y ruta | Quién | Respuesta |
|---|---|---|
| `GET /productos?nombre=` | público | `200` lista de productos; con `nombre`, solo los que lo contienen (sin distinguir mayúsculas) · `400` |
| `GET /productos/{id}` | público | `200` producto · `404` |
| `POST /productos` | `admin` | `201` producto creado · `400` · `401` · `403` |
| `PUT /productos/{id}` | `admin` | `200` producto actualizado (reemplazo completo) · `400` · `401` · `403` · `404` |
| `DELETE /productos/{id}` | `admin` | `204` · `401` · `403` · `404` |
| `POST /productos/{id}/reservar` | `cliente` | ver abajo |

`POST`/`PUT` reciben `nombre`, `descripcion`, `precio` y `stock`; se rechazan otros campos (por ejemplo `id`).

El parámetro opcional `nombre` de la consulta acepta de 1 a 100 caracteres; `%` y `_` se buscan como texto, no como
comodines.

### `POST /productos/{id}/reservar` — requiere token de `cliente`

```json
{ "cantidad": 2 }
```

- `cantidad`: entero de 1 a 100.
- Descuenta el stock de forma atómica (dos reservas simultáneas nunca dejan stock negativo).
- `200` → `{ "producto_id": 3, "cantidad_reservada": 2, "stock_restante": 10 }`
- `400` · `401` · `403` si el rol es `admin` · `404` producto inexistente · `409` stock insuficiente (el stock no
  cambia).

## 4. `pedidos` (puerto 3002)

Pedido:

```json
{
  "id": 15,
  "usuario_id": 7,
  "producto_id": 3,
  "cantidad": 2,
  "precio_unitario": 45.5,
  "total": 91.0,
  "estado": "confirmado",
  "creado_en": "2026-12-11T15:04:05Z"
}
```

- `usuario_id` sale del claim `sub` del token, **nunca** del cuerpo.
- `precio_unitario` sale de `productos` al momento de crear el pedido; `total = precio_unitario × cantidad`
  redondeado a 2 decimales. El pedido guarda esos datos, así que sigue igual aunque luego el producto cambie o se borre.

| Método y ruta | Quién | Respuesta |
|---|---|---|
| `POST /pedidos` | `cliente` | ver abajo |
| `GET /pedidos` | `cliente` o `admin` | `200` lista: el cliente ve solo los suyos; el admin, todos · `401` |
| `GET /pedidos/{id}` | dueño o `admin` | `200` pedido · `400` id inválido · `401` · `404` si no existe **o es de otro cliente** |

### `POST /pedidos` — requiere token de `cliente`

```json
{ "producto_id": 3, "cantidad": 2 }
```

- `cantidad`: entero de 1 a 100. Un pedido contiene **un solo producto**.
- Flujo:
  1. `GET {PRODUCTOS_URL}/productos/{producto_id}` → precio actual.
  2. `POST {PRODUCTOS_URL}/productos/{producto_id}/reservar` con el **mismo token del usuario**.
  3. Guarda el pedido y responde `201` con el pedido.
- Respuesta de `pedidos` según lo que conteste `productos` en los pasos 1 y 2 (en ningún caso se crea el pedido):

  | `productos` responde | `pedidos` responde |
  |---|---|
  | `401` (p. ej. el token expiró entre ambas validaciones) | `401` |
  | `404` (producto inexistente o borrado entre los pasos 1 y 2) | `404` |
  | `409` en la reserva (stock insuficiente) | `409` |
  | cualquier otro código, sin respuesta o más de 5 s de espera | `503` |

- Además: `400` entrada inválida · `401` · `403` si el rol es `admin`.

## 5. Comunicación entre servicios

```mermaid
sequenceDiagram
    participant C as Cliente HTTP
    participant A as auth :3001
    participant P as pedidos :3002
    participant R as productos :8000
    C->>A: POST /auth/login
    A-->>C: 200 access_token (JWT HS256)
    C->>P: POST /pedidos + Bearer token
    P->>P: valida JWT y rol cliente
    P->>R: GET /productos/{id}
    R-->>P: 200 producto (precio)
    P->>R: POST /productos/{id}/reservar + mismo token
    R->>R: valida JWT y descuenta stock
    R-->>P: 200 stock_restante
    P-->>C: 201 pedido
```

- En docker compose, `pedidos` llega a `productos` por `PRODUCTOS_URL=http://productos:8000`.
- Ningún servicio confía en datos de identidad que no vengan de un JWT válido.

## 6. Entorno de ejecución

- Cada servicio valida su entorno al arrancar (`JWT_SECRET` de 32 caracteres o más; en `auth`, además,
  `ADMIN_EMAIL` y `ADMIN_PASSWORD` de 12 caracteres o más; en `pedidos`, `PRODUCTOS_URL`) y no arranca si falta algo.
- `docker-compose.yml` define el healthcheck de los tres servicios contra `GET /health` y no reinicia un servicio más
  de 3 veces si falla al arrancar.
- Las pruebas e2e (T2.4) no usan el `.env` de nadie: `scripts/e2e.py` genera un `.env` temporal con secretos
  aleatorios, levanta el entorno con `docker compose --env-file <temporal> up`, ejecuta las pruebas y al terminar
  ejecuta `docker compose down -v`, de modo que cada ejecución empieza con bases vacías.

## 7. Limitaciones conocidas

- El registro responde `409` si el correo ya existe, lo que permite saber si un correo está registrado. Se acepta:
  el enunciado no exige ocultarlo y el límite de 20 peticiones por minuto dificulta recorrer listas de correos.

- Un cliente autenticado puede llamar a `reservar` directamente sin crear un pedido. Se acota con el máximo de
  100 unidades por reserva; cerrarlo exigiría credenciales propias entre servicios, fuera del alcance del enunciado.
- Si el pedido no se puede guardar después de reservar, la reserva no se revierte (`500`). Es un caso excepcional
  (fallo de la base local de `pedidos`) y se registra en el log del servicio.
