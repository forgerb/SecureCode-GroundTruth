# GH-002 v3: simulación de reglas de organización y denegaciones SSO

Los ocho casos de `data/ground_truth/gh002_v3_org_sso_simulated.json` y su huella en `benchmark/manifest_gh002_v3_org_sso.json` se congelaron en el commit `8c4b088` antes de compararlos con el candidato SecureCode `82fa3aeb5d65fce45164bf8eddbd1a6beb715148`. Los ocho produjeron el resultado esperado: un PASS para una regla de organización verificable y siete UNKNOWN para bypass, datos ocultos, denegaciones o identidades inconsistentes. Los 12 casos HTTP históricos también pasaron.

El caso de organización distinta de la propietaria encontró una clasificación PASS en el candidato anterior durante las pruebas de producto; se corrigió para devolver UNKNOWN. Las denegaciones representan respuestas HTTP 403 compatibles con una restricción de SSO, pero no demuestran que SSO sea la causa de cada 403. Los datos de GitHub se simulan, la API se ejecuta en proceso y se sustituyen autenticación, autorización y persistencia. No hay una organización real ni proveedor SSO en este experimento; no se extrapola a políticas de empresa o a todas las configuraciones de GitHub.

Referencias: [GitHub: autenticación REST y SAML SSO](https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api); [GitHub: rulesets de organización](https://docs.github.com/en/rest/orgs/rules).
