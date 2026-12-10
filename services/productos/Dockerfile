# Etapa 1: instala las dependencias fijadas con hashes en un entorno virtual.
FROM python:3.12.16-slim AS construccion
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
COPY requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install --require-hashes -r /tmp/requirements.txt

# Etapa 2: imagen final sin pip cache, sin pruebas y sin root.
FROM python:3.12.16-slim
ENV PATH=/opt/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=construccion /opt/venv /opt/venv
WORKDIR /app
COPY app ./app
# /app/data es el único directorio escribible (volumen de SQLite); el resto queda de root y solo lectura.
RUN useradd --system --uid 10001 --no-create-home productos && mkdir -p /app/data && chown productos /app/data
USER productos
EXPOSE 8000
# El healthcheck contra GET /health lo define docker-compose.yml.
CMD ["python", "-m", "app"]
