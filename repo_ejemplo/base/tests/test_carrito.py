"""Pruebas del carrito de compra: al menos una prueba por criterio de aceptación."""

from decimal import Decimal

import pytest

from carrito import Carrito


def test_ca01_agregar_y_subtotal_suma_precio_por_cantidad():
    carrito = Carrito()
    carrito.agregar("Lápiz", Decimal("1.50"), 4)
    carrito.agregar("Cuaderno", Decimal("3.25"), 2)
    assert carrito.subtotal() == Decimal("12.50")


def test_ca01_carrito_vacio_tiene_subtotal_cero():
    assert Carrito().subtotal() == Decimal("0")


def test_ca02_eliminar_producto_existente_por_nombre():
    carrito = Carrito()
    carrito.agregar("Lápiz", Decimal("1.50"), 4)
    carrito.agregar("Cuaderno", Decimal("3.25"), 2)
    carrito.eliminar("Lápiz")
    assert carrito.subtotal() == Decimal("6.50")


def test_ca02_eliminar_producto_inexistente_lanza_keyerror():
    carrito = Carrito()
    with pytest.raises(KeyError):
        carrito.eliminar("Fantasma")
