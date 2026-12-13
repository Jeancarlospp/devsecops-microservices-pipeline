"""Repositorio contra un archivo SQLite real: persistencia y reservas concurrentes."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy.orm import Session

from app.base_datos import crear_motor
from app.repositorio import DatosProducto, ProductosRepositorio, StockInsuficiente


@pytest.fixture
def ruta(tmp_path):
    return str(tmp_path / "productos.db")


def test_los_datos_persisten_al_reabrir(ruta):
    motor = crear_motor(ruta)
    with Session(motor) as sesion:
        ProductosRepositorio(sesion).crear(DatosProducto("Teclado", "", 4550, 12))
    motor.dispose()

    motor = crear_motor(ruta)
    with Session(motor) as sesion:
        assert ProductosRepositorio(sesion).obtener(1).precio_centavos == 4550
    motor.dispose()


def test_reservas_simultaneas_nunca_dejan_stock_negativo(ruta):
    motor = crear_motor(ruta)
    with Session(motor) as sesion:
        ProductosRepositorio(sesion).crear(DatosProducto("Teclado", "", 4550, 10))

    def reservar_una() -> bool:
        with Session(motor) as sesion:
            try:
                ProductosRepositorio(sesion).reservar(1, 1)
            except StockInsuficiente:
                return False
            return True

    with ThreadPoolExecutor(max_workers=8) as hilos:
        resultados = list(hilos.map(lambda _: reservar_una(), range(25)))

    with Session(motor) as sesion:
        assert ProductosRepositorio(sesion).obtener(1).stock == 0
    assert resultados.count(True) == 10
    motor.dispose()
