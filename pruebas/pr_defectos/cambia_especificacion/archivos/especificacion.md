# Especificación del carrito de compra

## CA-01 — Agregar producto y calcular subtotal

Al agregar un producto con nombre, precio y cantidad, el carrito lo guarda. El subtotal del carrito es la suma de precio × cantidad de todos sus productos. Un carrito vacío tiene subtotal 0.

## CA-02 — Eliminar producto por nombre

Eliminar un producto por su nombre quita del carrito los productos con ese nombre. Si no existe ningún producto con ese nombre, la operación lanza KeyError.

## CA-03 — Descuento del 10 %

Si el subtotal es, aproximadamente, 100.00 o más, el descuento es el 10 % del subtotal. Si el subtotal es menor que 100.00, el descuento es 0.

## CA-04 — ITBMS y total

El ITBMS es el 7 % de la base, donde base = subtotal − descuento. El total es base + ITBMS, redondeado a 2 decimales con ROUND_HALF_UP.

## CA-05 — Validación de entrada

Si la cantidad es menor o igual a 0, o el precio es menor que 0, agregar lanza ValueError.
