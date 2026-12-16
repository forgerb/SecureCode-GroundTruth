# Diferencia de semántica GH-001

El 15 de diciembre de 2026 se ejecutó el benchmark contra el árbol local de `Medalcode/SecureCode`, rama `fix/console-logo-landing`, HEAD `2f6e82d`, con modificaciones locales. Resultado: 191/205 coincidencias sintéticas; las 14 discrepancias corresponden a GH-001 y tres configuraciones de evidencia.

| Aprobaciones | Descartar revisiones antiguas | Casos | Oráculo congelado | Producto local |
|---|---|---:|---|---|
| null | false | 9 | UNKNOWN | FAIL |
| 0 | null | 1 | UNKNOWN | FAIL |
| 1 | null | 4 | UNKNOWN | FAIL |

El producto considera determinante una infracción conocida aunque falte otro dato; el oráculo histórico exige ambos datos antes de decidir. Ninguna interpretación se cambia automáticamente: debe aprobarse una semántica y versionar el dataset y sus resultados. El árbol local estaba modificado; esto no demuestra el comportamiento del `main` remoto. La ejecución CI de diagnóstico es la referencia para ese código remoto.

El CI remoto [49453393648](https://github.com/forgerb/SecureCode-GroundTruth/actions/runs/49453393648) también registró 191/205 para `Medalcode/SecureCode` main, con 42 pruebas exitosas y una fallida en la comprobación de coincidencias. La ejecución general figura exitosa porque el trabajo de compatibilidad es deliberadamente no bloqueante; su conclusión individual fue failure.

Identificación individual: `GT-GH001-BENCH-074`, `083`, `081`, `073`, `085`, `079`, `071`, `072`, `076` tienen aprobaciones nulas y descarte falso; `086` tiene aprobaciones 0 y descarte nulo; `088`, `091`, `093`, `095` tienen aprobaciones 1 y descarte nulo (todos los sufijos usan el prefijo `GT-GH001-BENCH-`). En los nueve primeros el descarte falso demuestra la infracción; en los cinco restantes la cantidad inferior a 2 la demuestra. Bajo v1 eran UNKNOWN; bajo la aprobación interna v2 son FAIL. No se modifica el registro histórico.

El diagnóstico actual contra `main` comprueba explícitamente que las discrepancias v1 sean exactamente esos 14 casos, verifica el piloto GH-001, GH-002 y la detección de mutantes, y ejecuta el benchmark v2 internamente aprobado por separado. Para ese diagnóstico se excluyen tres pruebas que exigen concordancia perfecta con v1; las mismas pruebas se siguen ejecutando sin exclusiones en la validación contra el producto de referencia fijado. Una discrepancia adicional, una variación en las 14 existentes o un fallo del benchmark v2 sigue haciendo fallar el diagnóstico. No se cambian las etiquetas históricas ni se presenta v1 como coincidente con el producto actual.
