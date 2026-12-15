# GH-002: auditoría de evidencia y decisión pendiente

La política aprobada distingue ausencia de protección comprobada (FAIL) de evidencia no observable (UNKNOWN). La respuesta 404 `Branch not protected` y `protected: false` son indicios observados, pero la observación capturada no establece por sí sola la capacidad efectiva de leer la configuración para todos los estados ni cubre rulesets. El contrato del adaptador actual transforma un 404 en UNKNOWN; no equivale a demostrar que la rama está protegida.

Se requiere contrastar permisos efectivos y fuentes de configuración, capturar respuestas de escenarios controlados protegido/no protegido y acceso insuficiente, y revisar las reglas de adquisición. Errores de red y 5xx deben evaluarse como errores técnicos HTTP 502 en una prueba de caja negra del servicio, no incluirse en la matriz de tres clases. Hasta completar ese experimento no se reetiqueta el 404 registrado ni se afirma que GH-002 esté validado empíricamente de forma completa.
