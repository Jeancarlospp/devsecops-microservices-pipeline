from decimal import ROUND_HALF_UP, Decimal


def subtotal(precio_unitario: Decimal, cantidad: int) -> Decimal:
    if cantidad < 1:
        raise ValueError("La cantidad debe ser al menos 1")
    return (precio_unitario * cantidad).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def total(subtotales: list[Decimal]) -> Decimal:
    return sum(subtotales, Decimal("0.00"))
