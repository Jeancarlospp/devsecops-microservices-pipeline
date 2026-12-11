FROM node:22.24.0-bookworm-slim AS dependencias
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund --ignore-scripts && npm rebuild better-sqlite3

FROM node:22.24.0-bookworm-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=dependencias /app/package.json ./
COPY --from=dependencias /app/node_modules ./node_modules
COPY src ./src
RUN mkdir -p /app/data && chown node:node /app/data
USER node
EXPOSE 3002
# Docker Compose verifica GET /health.
CMD ["node", "src/main.js"]
