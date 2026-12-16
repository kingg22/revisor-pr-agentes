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


def test_ca03_descuento_es_cero_por_debajo_de_100():
    carrito = Carrito()
    carrito.agregar("Televisor", Decimal("99.99"), 1)
    assert carrito.descuento() == Decimal("0")


def test_ca03_descuento_aplica_exactamente_en_100():
    carrito = Carrito()
    carrito.agregar("Monitor", Decimal("100.00"), 1)
    assert carrito.descuento() == Decimal("10.00")


def test_ca03_descuento_aplica_por_encima_de_100():
    carrito = Carrito()
    carrito.agregar("Silla", Decimal("150.00"), 1)
    assert carrito.descuento() == Decimal("15.00")


def test_ca04_total_sin_descuento_aplica_itbms():
    carrito = Carrito()
    carrito.agregar("Lápiz", Decimal("50.00"), 1)
    assert carrito.total() == Decimal("53.50")


def test_ca04_total_con_descuento_aplica_itbms_sobre_base_descontada():
    carrito = Carrito()
    carrito.agregar("Silla", Decimal("150.00"), 1)
    assert carrito.total() == Decimal("144.45")


def test_ca04_total_redondea_half_up():
    carrito = Carrito()
    carrito.agregar("Gomita", Decimal("1.50"), 1)
    assert carrito.total() == Decimal("1.61")


def test_ca05_cantidad_cero_lanza_valueerror():
    with pytest.raises(ValueError):
        Carrito().agregar("Lápiz", Decimal("1.00"), 0)


def test_ca05_cantidad_negativa_lanza_valueerror():
    with pytest.raises(ValueError):
        Carrito().agregar("Lápiz", Decimal("1.00"), -1)


def test_ca05_precio_negativo_lanza_valueerror():
    with pytest.raises(ValueError):
        Carrito().agregar("Lápiz", Decimal("-0.01"), 1)


def test_ca05_precio_cero_es_valido():
    carrito = Carrito()
    carrito.agregar("Muestra", Decimal("0"), 1)
    assert carrito.subtotal() == Decimal("0")
