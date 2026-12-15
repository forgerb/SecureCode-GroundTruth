# GH-001: semántica propuesta para evidencia parcial

Propuesta pendiente de aprobación: una infracción demostrada produce FAIL aun cuando falte el otro campo; PASS requiere ambos requisitos satisfechos; UNKNOWN se reserva para evidencia insuficiente sin una infracción demostrada. Los seis casos de `data/draft/gh001_partial_evidence_v2.json` hacen explícita la diferencia con el oráculo 1.0 congelado. `python scripts/check_draft_gh001_v2.py` compara la propuesta con el producto instalado y devuelve un código distinto de cero ante discrepancias.

Esta propuesta no sustituye el oráculo 1.0 ni modifica su manifiesto, resultados o métricas. Adoptarla exige aprobación de los responsables de la política y una nueva versión del dataset con su propia procedencia y mediciones. La coincidencia con la implementación no constituye validación independiente de la política.
