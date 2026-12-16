# Reglas de negocio

## Veredicto
| ID | Regla |
|---|---|
| RN-01 | Falla alguna prueba (del PR o de la base): `NO CUMPLE`. |
| RN-02 | Criterio sin evidencia, o posible incumplimiento según el modelo: `REVISIÓN MANUAL`. |
| RN-03 | Sospecha de prompt injection: `REVISIÓN MANUAL` (o `NO CUMPLE` si además falla una prueba). |
| RN-04 | El PR cambia especificación, tareas, estándares, aprobadores, configuración de pytest o pruebas existentes: `REVISIÓN MANUAL`. |
| RN-05 | Respuesta de agente inválida, cita o prueba inexistente, paso omitido o prueba omitida: `REVISIÓN MANUAL`. |
| RN-06 | `CUMPLE` solo si cada criterio tiene código citado y una prueba que pasa y lo nombra, sin alertas. |
| RN-07 | La matriz se construye con los `CA-xx` de la rama base, diga lo que diga el modelo. |

## Aprobación
| ID | Regla |
|---|---|
| RN-08 | Solo decide un aprobador listado en la rama base, con su código personal. |
| RN-09 | Una revisión admite una sola decisión (`APROBADO` o `RECHAZADO`). |
| RN-10 | Si la rama del PR cambió de SHA, la decisión se rechaza. |
| RN-11 | Toda decisión e intento rechazado queda en `datos/reportes/bitacora.jsonl`. |
