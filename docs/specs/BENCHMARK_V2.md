# Benchmark 2.0 de aprobación interna

`benchmark/manifest_v2.json` identifica y protege con SHA-256 las entradas sintéticas. `python benchmark/run_v2.py --product-repo ./SecureCode` comprueba hashes y número de casos, calcula expectativas con los oráculos v2 sin modificar las etiquetas históricas y muestra matrices y métricas por control. La salida identifica commits y, si Git puede determinarlo, si el árbol del producto contiene cambios. El paquete importado debe estar dentro del repositorio declarado.

GH-001 reutiliza 105 registros históricos, de los que 14 cambian de expectativa bajo la política internamente aprobada; GH-002 usa 100 registros sintéticos repetidos; GH-003 usa tres casos. No se interpretan como 208 observaciones independientes, ni como validación del adaptador de GitHub. La ausencia de GH-003 en el producto se informa como UNAVAILABLE, no como aprobación. Los artefactos históricos y su manifiesto siguen separados. La revisión independiente y los experimentos manuales y empíricos permanecen pendientes.

Con `--require-all-controls`, el comando termina con error si algún control no está disponible; CI usa esta opción para el diagnóstico del producto actual. Sin ella se permite ejecutar versiones históricas y se reporta explícitamente `UNAVAILABLE`.
