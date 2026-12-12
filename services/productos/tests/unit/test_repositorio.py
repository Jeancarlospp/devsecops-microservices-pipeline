import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.base_datos import crear_motor
from app.repositorio import DatosProducto, ProductoNoEncontrado, ProductosRepositorio, StockInsuficiente

TECLADO = DatosProducto(nombre="Teclado", descripcion="Mecánico, USB", precio_centavos=4550, stock=12)


@pytest.fixture
def repositorio():
    motor = crear_motor(":memory:")
    with Session(motor) as sesion:
        yield ProductosRepositorio(sesion)
    motor.dispose()


def test_crea_y_obtiene(repositorio):
    creado = repositorio.crear(TECLADO)
    assert creado.id == 1
    assert repositorio.obtener(1).nombre == "Teclado"
    with pytest.raises(ProductoNoEncontrado):
        repositorio.obtener(99)


def test_lista_en_orden_de_id(repositorio):
    repositorio.crear(TECLADO)
    repositorio.crear(DatosProducto("Ratón", "", 1500, 3))
    assert [p.nombre for p in repositorio.listar()] == ["Teclado", "Ratón"]


def test_filtra_por_parte_del_nombre_sin_distinguir_mayusculas(repositorio):
    repositorio.crear(TECLADO)
    repositorio.crear(DatosProducto("Ratón", "", 1500, 3))
    repositorio.crear(DatosProducto("Teclado numérico", "", 2000, 5))
    assert [p.nombre for p in repositorio.listar("TECLA")] == ["Teclado", "Teclado numérico"]
    assert repositorio.listar("monitor") == []


def test_los_comodines_de_like_se_buscan_como_texto(repositorio):
    repositorio.crear(TECLADO)
    repositorio.crear(DatosProducto("Descuento 50%", "", 1000, 1))
    assert [p.nombre for p in repositorio.listar("%")] == ["Descuento 50%"]
    assert repositorio.listar("_") == []


def test_reemplaza_todos_los_campos(repositorio):
    repositorio.crear(TECLADO)
    actualizado = repositorio.reemplazar(1, DatosProducto("Teclado 2", "Inalámbrico", 5000, 4))
    assert (actualizado.nombre, actualizado.descripcion, actualizado.precio_centavos, actualizado.stock) == (
        "Teclado 2",
        "Inalámbrico",
        5000,
        4,
    )
    with pytest.raises(ProductoNoEncontrado):
        repositorio.reemplazar(99, TECLADO)


def test_borra(repositorio):
    repositorio.crear(TECLADO)
    repositorio.borrar(1)
    with pytest.raises(ProductoNoEncontrado):
        repositorio.obtener(1)
    with pytest.raises(ProductoNoEncontrado):
        repositorio.borrar(1)


def test_no_reutiliza_el_id_de_un_producto_borrado(repositorio):
    repositorio.crear(TECLADO)
    repositorio.borrar(1)
    assert repositorio.crear(TECLADO).id == 2


def test_reserva_descuenta_y_devuelve_el_restante(repositorio):
    repositorio.crear(TECLADO)
    assert repositorio.reservar(1, 2) == 10
    assert repositorio.reservar(1, 10) == 0
    assert repositorio.obtener(1).stock == 0


def test_reserva_sin_stock_suficiente_no_cambia_el_stock(repositorio):
    repositorio.crear(TECLADO)
    with pytest.raises(StockInsuficiente):
        repositorio.reservar(1, 13)
    assert repositorio.obtener(1).stock == 12


def test_reserva_de_producto_inexistente(repositorio):
    with pytest.raises(ProductoNoEncontrado):
        repositorio.reservar(99, 1)


@pytest.mark.parametrize(
    "datos",
    [DatosProducto("Malo", "", 0, 1), DatosProducto("Malo", "", 100, -1)],
    ids=["precio cero", "stock negativo"],
)
def test_la_base_rechaza_valores_fuera_de_regla(repositorio, datos):
    with pytest.raises(IntegrityError):
        repositorio.crear(datos)
