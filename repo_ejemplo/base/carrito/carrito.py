"""Carrito de compra: productos y subtotal."""

from dataclasses import dataclass
from decimal import Decimal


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
    """Carrito de compra que guarda productos y calcula el subtotal."""

    def __init__(self) -> None:
        """Crea un carrito vacío."""
        self._items: list[Item] = []

    def agregar(self, nombre: str, precio: Decimal, cantidad: int) -> None:
        """Agrega un producto al carrito."""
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
