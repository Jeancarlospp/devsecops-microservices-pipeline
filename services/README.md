# Microservicios de la tienda

Proyecto basado en microservicios que el pipeline analiza (requisito 4.1.1 del enunciado). El contrato entre los
servicios está en [`docs/API.md`](../docs/API.md).

| Servicio | Carpeta | Lenguaje / framework | Puerto | Tarea |
|---|---|---|---|---|
| `auth` | [`auth/`](auth/) | TypeScript · NestJS | 3001 | T2.1 |
| `productos` | [`productos/`](productos/) | Python 3.12 · FastAPI | 8000 | T2.2 |
| `pedidos` | [`pedidos/`](pedidos/) | JavaScript · Express | 3002 | T2.3 |

Se levantan juntos con `docker-compose.yml` (raíz del repositorio):

```bash
cp .env.example .env     # y cambia los valores de ejemplo por secretos propios
docker compose up --build
```

## Requisitos comunes de cada servicio

- Valida sus variables de entorno al arrancar: sin `JWT_SECRET` (mínimo 32 caracteres) u otra variable obligatoria,
  no arranca y lo dice con un mensaje claro.
- Persistencia en SQLite: archivo en `DB_PATH` (dentro del volumen `/app/data` en docker) y base en memoria en las
  pruebas.
- Pruebas separadas por tipo (estructura obligatoria del PLAN): unitarias, integración, API y autenticación.
- `Dockerfile` que ejecuta el servicio con un usuario **sin privilegios**, crea `/app/data` con ese usuario como
  dueño y no copia secretos. El healthcheck lo define `docker-compose.yml` con `node -e` o `python -c` contra
  `GET /health` (la imagen debe incluir `node` o `python`, como cualquier imagen oficial).
- Funciona con las restricciones de `docker-compose.yml`: sistema de archivos de solo lectura (solo escribe en
  `/app/data` y `/tmp`), sin capacidades de Linux (`cap_drop: ALL`) y con `no-new-privileges`.
