# Etapa 1: compila TypeScript y deja solo las dependencias de producción.
FROM node:22.24.0-bookworm-slim AS construccion
WORKDIR /app
COPY package.json package-lock.json ./
# Sin scripts de instalación salvo los dos módulos nativos aprobados en allowScripts (npm 10 de la imagen
# no aplica allowScripts).
RUN npm ci --no-audit --no-fund --ignore-scripts && npm rebuild bcrypt better-sqlite3
COPY tsconfig.json tsconfig.build.json ./
COPY src ./src
RUN npm run build && npm prune --omit=dev

# Etapa 2: imagen final sin código fuente, sin herramientas de compilación y sin root.
FROM node:22.24.0-bookworm-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=construccion /app/package.json ./
COPY --from=construccion /app/node_modules ./node_modules
COPY --from=construccion /app/dist ./dist
# /app/data es el único directorio escribible (volumen de SQLite); el resto queda de root y solo lectura.
RUN mkdir -p /app/data && chown node:node /app/data
USER node
EXPOSE 3001
# El healthcheck contra GET /health lo define docker-compose.yml.
CMD ["node", "dist/main.js"]
