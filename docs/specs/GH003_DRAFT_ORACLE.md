# GH-003: propuesta de oráculo independiente

Estado: borrador, pendiente de aprobación de política. Evidencia normalizada: `required_signatures_enabled` booleano o nulo. Verdadero → PASS; falso → FAIL; nulo → UNKNOWN. La rama identifica el alcance, sin afirmar que se hayan revisado firmas individuales o rulesets.

El endpoint de firmas debe proporcionar un booleano explícito para una conclusión; respuestas inaccesibles o ambiguas producen UNKNOWN. Esta propuesta se basa en el contrato retrospectivo local de SecureCode, por lo que requiere revisión independiente antes de convertirse en ground truth autoritativo. La línea base congelada del producto no incluye GH-003; no debe atribuirse a ella validación de este control.

Los tres casos propuestos están en `data/draft/gh003_cases.json`. La prueba de integración los ejecuta si el producto dispone del control, y se omite explícitamente cuando la versión fijada aún no lo incluye. No forman parte del manifiesto ni de las métricas históricas.
