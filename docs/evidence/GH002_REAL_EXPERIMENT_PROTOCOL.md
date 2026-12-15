# Protocolo pendiente: GH-002 con GitHub real

Estado: preparado, no ejecutado. El responsable deberá proporcionar repositorios de prueba y credenciales con alcance mínimo, o autorizar explícitamente la configuración de recursos de prueba. No se modifican reglas ni ramas existentes durante la preparación.

| Escenario | Evidencia a verificar | Expectativa |
|---|---|---|
| Protección activa | Rama por defecto y configuración consultables; protección confirmada | PASS |
| Ausencia demostrada | Rama existente y ausencia confirmada por una fuente autorizada y revisión de rulesets | FAIL según política; contrastar con producto |
| Permisos insuficientes | Comparación con observación autorizada; acceso limitado documentado sin revelar tokens | UNKNOWN |
| Rama o repositorio no accesible | Identidad y contexto de permisos documentados | UNKNOWN |
| Error de transporte o servidor | Simulador controlado o evidencia confiable del fallo | Error técnico HTTP 502; fuera de matriz de tres clases |

Antes de ejecutar, registrar versión de política, commit limpio del producto, identidad del entorno, permisos efectivos sin secretos, configuración de branch protection y rulesets, hora UTC, casos y hashes del conjunto. Capturar el resultado HTTP y evidencia mínima necesaria, eliminar credenciales y datos sensibles, registrar quién revisó y conservar las respuestas de forma segura. Un 404 aislado no prueba ausencia ni permisos insuficientes. No modificar configuraciones para crear escenarios sin autorización específica; no inferir independencia de la cuenta que ejecuta el experimento.

Tras ejecutar, comparar cada dictamen con el oráculo aprobado, conservar discrepancias y errores técnicos por separado, registrar limitaciones y revisión, y calcular matrices solo sobre resultados clasificables. No usar la cantidad de consultas repetidas como cantidad de configuraciones independientes.
