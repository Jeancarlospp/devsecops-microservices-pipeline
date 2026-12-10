"""Creación de la aplicación FastAPI."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.configuracion import Configuracion


async def _entrada_invalida(_peticion: Request, error: RequestValidationError) -> JSONResponse:
    """El contrato usa 400 (no el 422 de FastAPI) y no devuelve los valores recibidos."""
    detalle = [{"campo": ".".join(map(str, e["loc"])), "error": e["msg"]} for e in error.errors()]
    return JSONResponse(status_code=400, content=jsonable_encoder({"detail": detalle}))


def crear_app(configuracion: Configuracion) -> FastAPI:
    # Sin /docs ni /openapi.json: la API se documenta en docs/API.md.
    app = FastAPI(title="productos", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.configuracion = configuracion
    app.add_exception_handler(RequestValidationError, _entrada_invalida)

    @app.get("/health")
    def salud() -> dict[str, str]:
        return {"estado": "ok"}

    return app
