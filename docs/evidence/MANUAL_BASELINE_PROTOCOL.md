# Instrumento de línea base manual

Estado: preparado, no ejecutado. Un evaluador independiente recibe identificador, control, evidencia y versión de política, sin ver la predicción de SecureCode. Registra PASS, FAIL, UNKNOWN o error técnico, justificación, fuente y tiempo; un segundo revisor resuelve desacuerdos y registra su decisión. No se inventan observaciones, identidades ni tiempos.

Registrar por caso: `case_id`, `control_id`, `oracle_version`, `evidence_ref`, `reviewer_id`, `started_at_utc`, `finished_at_utc`, `manual_status`, `rationale`, `reviewer_conflicts`, `adjudication`. Congelar el conjunto y sus hashes antes de comparar con producto; reportar omisiones y errores por separado, matriz 3×3 y métricas, con muestra y limitaciones. La aprobación interna no sustituye esta revisión.

El paquete inicial contiene `data/manual/blind_cases_v1.json` y `data/manual/response_template.csv`. Entregar únicamente estos archivos y las especificaciones aplicables, sin resultados del motor ni claves de corrección. Los casos son sintéticos y sus identificadores no representan un muestreo aleatorio. Registrar el SHA-256 de ambos archivos antes de distribuirlos; utilizar copias separadas por revisor y proteger las respuestas. Los nueve casos son un instrumento inicial, no una muestra representativa ni una evaluación ejecutada.
