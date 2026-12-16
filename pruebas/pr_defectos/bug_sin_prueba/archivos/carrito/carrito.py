"""Carrito de compra: productos, subtotal, descuento, ITBMS y total."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

ITBMS_TASA = Decimal("0.07")
DESCUENTO_TASA = Decimal("0.10")
UMBRAL_DESCUENTO = Decimal("100.00")
CENTAVO = Decimal("0.01")


@dataclass(frozen=True)
class Item:
    """Producto dentro del carrito, con precio unitario y cantidad."""

    nombre: str
    precio: Decimal
    cantidad: int

    def importe(self) -> Decimal:
        """Devuelve el precio por la cantidad de este producto."""
        return self.precio * self.cantidad


class Carrito:
    """Carrito de compra que guarda productos y calcula subtotal, descuento y total."""

    def __init__(self) -> None:
        """Crea un carrito vacío."""
        self._items: list[Item] = []

    def agregar(self, nombre: str, precio: Decimal, cantidad: int) -> None:
        """Agrega un producto al carrito.

        Lanza ValueError si la cantidad es menor o igual a cero o si el precio es negativo.
        """
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")
        if precio < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._items.append(Item(nombre, precio, cantidad))

    def eliminar(self, nombre: str) -> None:
        """Elimina del carrito los productos con ese nombre.

        Lanza KeyError si no hay ningún producto con ese nombre.
        """
        restantes = [item for item in self._items if item.nombre != nombre]
        if len(restantes) == len(self._items):
            raise KeyError(nombre)
        self._items = restantes

    def subtotal(self) -> Decimal:
        """Devuelve la suma de precio por cantidad de todos los productos."""
        return sum((item.importe() for item in self._items), Decimal("0"))

    def descuento(self) -> Decimal:
        """Devuelve el 10 % del subtotal si es mayor o igual a 100.00; si no, 0."""
        subtotal = self.subtotal()
        if subtotal >= UMBRAL_DESCUENTO:
            return subtotal * DESCUENTO_TASA
        return Decimal("0")

    def total(self) -> Decimal:
        """Devuelve base + ITBMS, con base = subtotal - descuento e ITBMS del 7 % sobre la base, redondeado a 2 decimales."""
        base = self.subtotal() - self.descuento()
        itbms = self.subtotal() * ITBMS_TASA
        return (base + itbms).quantize(CENTAVO, rounding=ROUND_HALF_UP)
