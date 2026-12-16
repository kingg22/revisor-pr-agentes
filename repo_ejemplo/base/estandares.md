# Estándares de desarrollo

## EST-01 — Type hints en funciones públicas

Todas las funciones y métodos públicos declaran el tipo de sus parámetros y de su valor de retorno.

## EST-02 — Docstrings en clases y funciones públicas

Cada clase y cada función o método público tiene un docstring que describe su propósito.

## EST-03 — Decimal para dinero

Los montos de dinero se representan con decimal.Decimal. Nunca se usa float para precios, subtotales, descuentos ni totales.

## EST-04 — Sin print en la librería

El código de la librería no usa print. Los mensajes se devuelven o se lanzan como excepciones.

## EST-05 — Una prueba por criterio

Cada criterio de aceptación tiene al menos una prueba cuyo nombre empieza por test_caNN_ (por ejemplo, test_ca03_descuento), donde NN es el número del criterio.
