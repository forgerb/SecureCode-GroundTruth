# GH-003: tipos inválidos en el motor local

En una comprobación exploratoria del 15 de diciembre de 2026, el árbol local de SecureCode `2f6e82d` con modificaciones recibió directamente `GH003Evidence` con `required_signatures_enabled` igual a `1`, `0`, `"true"` y `[]`. El evaluador devolvió UNKNOWN en los cuatro casos. No se observó coerción a PASS o FAIL; tampoco se observó el rechazo mediante excepción exigido por el oráculo v2 para entradas inválidas.

Esto no prueba el comportamiento de la API HTTP ni del `main` remoto, y un objeto Python creado directamente no equivale a una petición externa validada. Falta una prueba de caja negra con entradas inválidas y un producto identificable y limpio. No se modificó el producto ni se cuentan entradas inválidas como casos UNKNOWN válidos de la matriz de cumplimiento.
