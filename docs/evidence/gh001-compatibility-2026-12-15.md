# Diferencia de semántica GH-001

El 15 de diciembre de 2026 se ejecutó el benchmark contra el árbol local de `Medalcode/SecureCode`, rama `fix/console-logo-landing`, HEAD `2f6e82d`, con modificaciones locales. Resultado: 191/205 coincidencias sintéticas; las 14 discrepancias corresponden a GH-001 y tres configuraciones de evidencia.

| Aprobaciones | Descartar revisiones antiguas | Casos | Oráculo congelado | Producto local |
|---|---|---:|---|---|
| null | false | 9 | UNKNOWN | FAIL |
| 0 | null | 1 | UNKNOWN | FAIL |
| 1 | null | 4 | UNKNOWN | FAIL |

El producto considera determinante una infracción conocida aunque falte otro dato; el oráculo histórico exige ambos datos antes de decidir. Ninguna interpretación se cambia automáticamente: debe aprobarse una semántica y versionar el dataset y sus resultados. El árbol local estaba modificado; esto no demuestra el comportamiento del `main` remoto. La ejecución CI de diagnóstico es la referencia para ese código remoto.

El CI remoto [49453393648](https://github.com/forgerb/SecureCode-GroundTruth/actions/runs/49453393648) también registró 191/205 para `Medalcode/SecureCode` main, con 42 pruebas exitosas y una fallida en la comprobación de coincidencias. La ejecución general figura exitosa porque el trabajo de compatibilidad es deliberadamente no bloqueante; su conclusión individual fue failure.
