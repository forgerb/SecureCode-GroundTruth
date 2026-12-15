# Auditoría de independencia, 15 de diciembre de 2026

GroundTruth y SecureCode están en repositorios separados. El CI de GroundTruth descarga SecureCode como producto bajo prueba. Esta separación técnica no demuestra independencia organizacional, de autoría o de revisión.

En el commit `f4a036a`, autor y committer constan como Medalcode y Git informa `N` (sin firma criptográfica). La cuenta activa de publicación era forgerb y la configuración local de autoría Git era Medalcode. La identidad de autor, la cuenta autenticada y una firma criptográfica son hechos distintos: esta inspección no demuestra que los revisores sean independientes ni enumera los accesos de terceros. No se cambió la identidad ni la configuración de permisos.

Las decisiones registradas como aprobadas por el propietario son internas; se requiere revisión externa para afirmar independencia de validación.
