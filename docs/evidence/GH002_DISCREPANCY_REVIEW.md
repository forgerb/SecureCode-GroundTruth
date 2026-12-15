# Revisión de la discrepancia GH-002

En el experimento controlado del 15 de diciembre de 2026, la referencia interna de ausencia de protección fue FAIL y el producto `3a0491ada7a1c5aa863e44d34ccb8580dbfd2ed3` devolvió UNKNOWN. La referencia se basó en la configuración administrativa controlada, rama `protected: false`, respuesta `Branch not protected` y ningún ruleset devuelto; no solo en el 404. La configuración protegida y la consulta sin autenticación sirvieron como controles.

El adaptador consulta repositorio, rama y endpoint de protección: solo un 200 del último produce `protection_enabled: true`; los demás estados de acceso 4xx se normalizan a `null`. El motor traduce `null` a UNKNOWN. Así evita que un 404 por falta de acceso se convierta en FAIL, pero no utiliza la evidencia contextual del experimento para confirmar ausencia. Esto es una limitación del contrato de adquisición frente al criterio aprobado, no evidencia de que la rama esté protegida.

Una posible evolución requiere definir qué fuentes y permisos demuestran ausencia, incluyendo rulesets y errores ambiguos, y preservar UNKNOWN cuando no se pueda confirmar. Debe acordarse y probarse en SecureCode por separado, sin cambiar el Ground Truth para obtener concordancia. No se modificó SecureCode; este documento no afirma que el 404 por sí solo implique FAIL.
