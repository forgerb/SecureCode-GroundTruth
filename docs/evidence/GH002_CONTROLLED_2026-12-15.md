# Experimento GH-002 en GitHub real: 15 de diciembre de 2026

El propietario creó dos repositorios públicos dedicados. Se activó protección clásica en `forgerb/SecureCode-GT-Protected` (una aprobación y descarte de revisiones antiguas); `forgerb/SecureCode-GT-Unprotected` se dejó sin protección. Ambas ramas predeterminadas son `main`; la consulta de rulesets del repositorio no devolvió entradas. Las observaciones estructuradas, commits de rama y resultados están en `data/empirical/gh002_controlled_2026-12-15.json`. Son transcripciones estructuradas, no capturas HTTP completas.

| Escenario | Evidencia observada | Referencia interna | SecureCode |
|---|---|---|---|
| Protegido | Rama `protected: true`; endpoint protección 200 | PASS | PASS |
| Sin protección | Rama `protected: false`; endpoint 404 `Branch not protected`; sin rulesets listados | FAIL | UNKNOWN |
| Protegido sin autenticación | Endpoint de protección 401; configuración protegida corroborada con acceso administrativo | UNKNOWN | UNKNOWN |

La misma sesión con acceso administrativo pudo consultar la protección del repositorio protegido; se verificaron las configuraciones bajo control del propietario. La referencia FAIL del segundo caso se apoya en este conjunto de evidencia, no en el 404 aislado. El adaptador de SecureCode conserva UNKNOWN ante 404 ambiguo: se registra la discrepancia sin cambiar el producto ni alterar el oráculo para ocultarla.

Se ejecutó `get_gh002_evidence` y `evaluate_gh002` de una copia limpia de SecureCode `3a0491ada7a1c5aa863e44d34ccb8580dbfd2ed3`, usando temporalmente la credencial activa sin almacenarla; se repitió sin token. La ejecución ejercita adquisición real y motor, no la API HTTP del producto ni PostgreSQL. Los tres casos abarcan dos configuraciones y dos contextos de autenticación: dos coincidencias de tres, sin que esto constituya una muestra estadística. La aprobación y ejecución son internas, sin revisión externa. Falta estudiar otros perfiles autenticados con permisos insuficientes y otros tipos de reglas. Los resultados no justifican declarar cumplidos OE2 u OE3.
