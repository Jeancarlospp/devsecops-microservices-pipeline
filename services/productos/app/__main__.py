"""Arranque: `python -m app`. Valida el entorno antes de levantar el servidor."""

import os
import sys

import uvicorn

from app.configuracion import ErrorConfiguracion, cargar_configuracion
from app.main import crear_app


def main() -> None:
    try:
        configuracion = cargar_configuracion(os.environ)
    except ErrorConfiguracion as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    uvicorn.run(crear_app(configuracion), host="0.0.0.0", port=configuracion.puerto, server_header=False)  # noqa: S104 (contenedor)


if __name__ == "__main__":
    main()
