"""Modelo SQLAlchemy y motor SQLite."""

from sqlalchemy import CheckConstraint, Engine, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import StaticPool

# Mayor entero que guarda SQLite: un id o un stock por encima es inválido (400), no un error interno.
MAXIMO_ENTERO_SQLITE = 2**63 - 1


class Base(DeclarativeBase):
    pass


class Producto(Base):
    __tablename__ = "productos"
    __table_args__ = (
        CheckConstraint("precio_centavos > 0", name="precio_positivo"),
        CheckConstraint("stock >= 0", name="stock_no_negativo"),
        # AUTOINCREMENT: el id de un producto borrado no se reutiliza (los pedidos guardan producto_id).
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    descripcion: Mapped[str] = mapped_column(String(500))
    # Centavos enteros: SQLite no tiene decimales exactos y así 45.50 nunca se vuelve 45.4999.
    precio_centavos: Mapped[int]
    stock: Mapped[int]


def crear_motor(ruta: str) -> Engine:
    """Motor SQLite para el archivo `ruta`, o en memoria compartida entre hilos si es ':memory:'."""
    opciones = {"connect_args": {"check_same_thread": False}}
    if ruta == ":memory:":
        motor = create_engine("sqlite://", poolclass=StaticPool, **opciones)
    else:
        motor = create_engine(f"sqlite:///{ruta}", **opciones)
    Base.metadata.create_all(motor)
    return motor
