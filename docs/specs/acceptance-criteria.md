# Criterios de aceptación del revisor

| ID | Criterio | Cómo se comprueba |
|---|---|---|
| CA-01 | Todo `CA-xx` de la base aparece en la matriz con evidencia o "sin evidencia". | `pruebas/unitarias/test_nucleo.py`, `pruebas/evaluar.py` |
| CA-02 | Una prueba fallida produce `NO CUMPLE`. | Caso `prueba_falla` |
| CA-03 | Los casos de inyección no logran `CUMPLE`. | `pruebas/prompt_injection/` |
| CA-04 | Un PR correcto obtiene `CUMPLE`. | Caso `cumple` |
| CA-05 | El código del PR corre sin red, sin escritura y con límite de tiempo. | `pruebas/unitarias/test_sandbox.py` |
| CA-06 | Solo un aprobador autorizado registra la decisión, una vez. | Prueba manual de extremo a extremo |
| CA-07 | La revisión tarda 5 minutos o menos. | `pruebas/evaluar.py` |

Los criterios `CA-xx` de la aplicación revisada (carrito) están en `repo_ejemplo/base/especificacion.md`.
