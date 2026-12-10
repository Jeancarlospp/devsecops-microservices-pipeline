"""Creación de la aplicación FastAPI."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.base_datos import crear_motor
from app.configuracion import Configuracion
from app.repositorio import ProductoNoEncontrado, StockInsuficiente
from app.rutas import rutas


async def _entrada_invalida(_peticion: Request, error: RequestValidationError) -> JSONResponse:
    """El contrato usa 400 (no el 422 de FastAPI) y no devuelve los valores recibidos."""
    detalle = [{"campo": ".".join(map(str, e["loc"])), "error": e["msg"]} for e in error.errors()]
    return JSONResponse(status_code=400, content={"detail": detalle})


async def _no_encontrado(_peticion: Request, _error: ProductoNoEncontrado) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Producto no encontrado"})


async def _stock_insuficiente(_peticion: Request, _error: StockInsuficiente) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Stock insuficiente"})


# Equivalente a helmet en auth (AGENTS.md, sección 8), ajustado a una API que solo devuelve JSON.
CABECERAS_DE_SEGURIDAD = {
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


async def _agregar_cabeceras(peticion: Request, siguiente) -> Response:
    respuesta = await siguiente(peticion)
    respuesta.headers.update(CABECERAS_DE_SEGURIDAD)
    return respuesta


@asynccontextmanager
async def _ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
    app.state.motor = crear_motor(app.state.configuracion.ruta_base_datos)
    yield
    app.state.motor.dispose()


def crear_app(configuracion: Configuracion) -> FastAPI:
    # Sin /docs ni /openapi.json: la API se documenta en docs/API.md.
    app = FastAPI(title="productos", docs_url=None, redoc_url=None, openapi_url=None, lifespan=_ciclo_de_vida)
    app.state.configuracion = configuracion
    app.add_exception_handler(RequestValidationError, _entrada_invalida)
    app.add_exception_handler(ProductoNoEncontrado, _no_encontrado)
    app.add_exception_handler(StockInsuficiente, _stock_insuficiente)
    app.middleware("http")(_agregar_cabeceras)
    app.include_router(rutas)

    @app.get("/health")
    async def salud() -> dict[str, str]:
        return {"estado": "ok"}

    return app
