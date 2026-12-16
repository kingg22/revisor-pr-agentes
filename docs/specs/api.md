# API del servidor del host

`http://127.0.0.1:8765`. Toda petición exige `Authorization: Bearer $REVISOR_TOKEN` (si no, 401).

## Herramientas MCP (Streamable HTTP, `/mcp`)
| Herramienta | Parámetros | Devuelve |
|---|---|---|
| `leer_diff` | `revision_id` | diff, cambios, alertas |
| `leer_contexto` | `revision_id` | criterios, tareas, estándares, aprobadores (rama base) |
| `ejecutar_pruebas` | `revision_id` | resultados `pr` y `base` |
| `buscar_estandares` | `revision_id`, `consulta` (opcional) | estándares aplicables |

## Rutas internas (POST)
| Ruta | Cuerpo |
|---|---|
| `/revisiones` | `repo`, `rama_base`, `rama_pr`, `autor`, `descripcion` |
| `/revisiones/{id}/guardrails` | — |
| `/revisiones/{id}/agentes/{especificacion\|pruebas\|estandares}` | — |
| `/revisiones/{id}/veredicto` | — |
| `/revisiones/{id}/enlace` | `url` (solo local) |
| `/revisiones/{id}/decision` | `usuario`, `codigo`, `decision`, `comentario` |

Los errores de validación devuelven 400 con `{"error": "..."}`.
