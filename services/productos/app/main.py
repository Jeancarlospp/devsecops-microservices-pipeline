"""Creación de la aplicación FastAPI."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.base_datos import crear_motor
from app.configuracion import Configuracion
from app.rutas import rutas


async def _entrada_invalida(_peticion: Request, error: RequestValidationError) -> JSONResponse:
    """El contrato usa 400 (no el 422 de FastAPI) y no devuelve los valores recibidos."""
    detalle = [{"campo": ".".join(map(str, e["loc"])), "error": e["msg"]} for e in error.errors()]
    return JSONResponse(status_code=400, content=jsonable_encoder({"detail": detalle}))


@asynccontextmanager
async def _ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
    yield
    app.state.motor.dispose()


def crear_app(configuracion: Configuracion) -> FastAPI:
    # Sin /docs ni /openapi.json: la API se documenta en docs/API.md.
    app = FastAPI(title="productos", docs_url=None, redoc_url=None, openapi_url=None, lifespan=_ciclo_de_vida)
    app.state.configuracion = configuracion
    app.state.motor = crear_motor(configuracion.ruta_base_datos)
    app.add_exception_handler(RequestValidationError, _entrada_invalida)
    app.include_router(rutas)

    @app.get("/health")
    def salud() -> dict[str, str]:
        return {"estado": "ok"}

    return app
