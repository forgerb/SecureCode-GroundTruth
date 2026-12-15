# Oráculos aprobados internamente, versión 2

El responsable del proyecto aprobó el 15 de diciembre de 2026 las siguientes decisiones. Esta aprobación es interna y no constituye revisión externa independiente. Los datasets, manifiesto y resultados históricos 1.0 se conservan sin cambios.

## GH-001

El operador AND aplica FAIL > UNKNOWN > PASS: cualquier infracción demostrada implica FAIL; si no hay infracción y falta evidencia, UNKNOWN; ambos requisitos satisfechos producen PASS. Los casos propuestos están en `data/draft/gh001_partial_evidence_v2.json`. Las 14 discrepancias del benchmark histórico siguen siendo resultados válidos bajo el oráculo histórico y no se reetiquetan para alcanzar concordancia.

El conjunto separado `data/ground_truth/gh001_benchmark_105_v2_internal.json` aplica esa decisión a las mismas 105 evidencias, conserva los identificadores y registra su origen en el SHA-256 de v1. Su huella se fija en `benchmark/manifest_v2.json`. Catorce etiquetas pasan de UNKNOWN a FAIL de acuerdo con la política aprobada; el dataset histórico y su evaluación no se alteran. El benchmark comprueba las etiquetas congeladas contra el oráculo v2 antes de compararlas con el producto. Se trata de una versión aprobada internamente y de datos sintéticos, no de una medición poblacional.

## GH-003

La exigencia de firmas `true` produce PASS, `false` FAIL y `null` UNKNOWN. Se evalúa la configuración de la rama, no la firma criptográfica de cada commit. Las entradas ausentes o de tipo incompatible deben rechazarse sin coerción y no convertirse en un dictamen de cumplimiento. Los casos de `data/draft/gh003_cases.json` aún requieren incorporación formal a un benchmark versionado y revisión independiente.

## GH-002: pendiente de auditoría

Protección comprobada produce PASS; ausencia comprobada, FAIL; acceso o evidencia inconclusos, UNKNOWN. Un 404 no demuestra por sí solo ausencia de protección, pues también puede ocultar permisos insuficientes. Los errores de red y 5xx son errores técnicos, no clasificaciones de cumplimiento. El contrato del adaptador y el informe deben reconciliarse mediante evidencia de adquisición; no se cambia SecureCode para ocultar diferencias.
