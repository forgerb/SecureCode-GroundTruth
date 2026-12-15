# GH-002 v3: prueba HTTP sintética independiente

El conjunto `data/ground_truth/gh002_v3_http_synthetic.json` se congeló en GroundTruth `26ea829e94fdd912a8da34b77c4493a534e9ee64`, SHA-256 `c4becff9fabdecbad92190b880f3ccc0bd8dc47c307161c41b05b38c5d0e57ac`, antes de ejecutar la comparación contra SecureCode `c121ba71615b124c1dea9064e8202f5a617eca47`. Se observaron 12/12 coincidencias: PASS 2, FAIL 4, UNKNOWN 6; accuracy y precisión, recall y F1 macro, micro y ponderado son 1,0 en este conjunto.

La prueba atraviesa el endpoint v2 y la adquisición del producto usando respuestas GitHub simuladas. Autenticación, autorización y persistencia se sustituyen en memoria; no es un ensayo de seguridad de acceso, PostgreSQL, red o GitHub real. Incluye protección clásica, ausencia corroborada, 404 ambiguo, reglas de eliminación y force push, ruleset con revisión, bypass, identidad inconsistente y evidencia incompleta. El resultado no demuestra validez estadística ni cierra por sí solo OE2 u OE3.

La prueba se repitió sobre el candidato limpio `bb7b556df4614a7f681f8c891f2054edc7eb11e4` y produjo 12/12 coincidencias. El conjunto de dominio v3 también produjo 15/15; son pruebas diferentes y no se suman como observaciones empíricas. El candidato añade el tratamiento conservador de datos upstream malformados; no prueba todavía tokens fine-grained limitados, SSO ni reglas de organización reales.
