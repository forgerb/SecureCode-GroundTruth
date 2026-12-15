# Revisión de la discrepancia GH-002

En el experimento controlado del 15 de diciembre de 2026, la referencia interna de ausencia de protección fue FAIL y el producto `3a0491ada7a1c5aa863e44d34ccb8580dbfd2ed3` devolvió UNKNOWN. La referencia se basó en la configuración administrativa controlada, rama `protected: false`, respuesta `Branch not protected` y ningún ruleset devuelto; no solo en el 404. La configuración protegida y la consulta sin autenticación sirvieron como controles.

El adaptador consulta repositorio, rama y endpoint de protección: solo un 200 del último produce `protection_enabled: true`; los demás estados de acceso 4xx se normalizan a `null`. El motor traduce `null` a UNKNOWN. Así evita que un 404 por falta de acceso se convierta en FAIL, pero no utiliza la evidencia contextual del experimento para confirmar ausencia. Esto es una limitación del contrato de adquisición frente al criterio aprobado, no evidencia de que la rama esté protegida.

Una posible evolución requiere definir qué fuentes y permisos demuestran ausencia, incluyendo rulesets y errores ambiguos, y preservar UNKNOWN cuando no se pueda confirmar. Debe acordarse y probarse en SecureCode por separado, sin cambiar el Ground Truth para obtener concordancia. No se modificó SecureCode; este documento no afirma que el 404 por sí solo implique FAIL.

## Rama no identificada: discrepancia adicional

El oráculo documentado requiere UNKNOWN si la rama predeterminada es vacía o nula. En el motor del commit limpio indicado, una evidencia construida directamente con rama `""` y protección `true` produjo PASS; con protección `false` produjo FAIL. Son dos fallos de la prueba diagnóstica `test_normalized_evidence_without_branch_is_unknown`, no observaciones de una solicitud HTTP ni evidencia de que el adaptador de GitHub produzca estas combinaciones. El oráculo v2 ahora hace explícita la condición; el producto no se modificó. La prueba HTTP simulada de adquisición se mantiene separada y sus ocho casos pasaron.

La versión 1.1 de `GH002_ORACLE.md` corrige la antigua afirmación de que un 404 con rama existente demostraba por sí solo ausencia de protección. [GitHub documenta](https://docs.github.com/en/rest/branches/branch-protection) el endpoint de protección y [los endpoints de reglas](https://docs.github.com/en/rest/repos/rules), pero el experimento debe determinar permisos y alcance efectivo en cada escenario; una respuesta ambigua no se convierte automáticamente en FAIL.

Un [ensayo adicional](GH002_RULESET_EXPERIMENT_2026-12-15.md) encontró una rama con ruleset activo y `protected: true` cuyo endpoint de protección clásica respondió 404. El ruleset únicamente restringía eliminación, de modo que identificar una rama como protegida tampoco demuestra por sí solo el objetivo de impedir merges sin revisión.
