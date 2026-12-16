# AI Development Log

## Quién hizo qué
| Actor | Rol | Aporte |
|---|---|---|
| Rey Acosta (humano) | Director del proyecto | Tema, problema, outcome y arquitectura (Entregable 1); decisiones de alcance; aprobación del plan; autorización de publicación |
| Claude Sonnet 5.5 (Claude Code) | Agente principal | Plan, núcleo, guardrails, veredicto, agentes, RAG, servidor MCP, flujo n8n, pruebas, specs, diagrama final y presentación |
| Claude Haiku (subagentes) | Tareas delegadas | Repositorio de ejemplo, casos de prueba y README de capas, revisados por el agente principal |
| qwen2.5-coder:7b (local) | Agentes del producto | Analizan especificación, pruebas y estándares de cada PR |

## Decisiones del humano
- Aplicación de ejemplo: carrito y facturación.
- Guardrails y veredicto en Python, orquestados por n8n.
- Desarrollo con Git local; publicación en GitHub al final.

## Problemas encontrados y correcciones
| Problema | Corrección |
|---|---|
| El modelo devolvía `CA-01 (título)` y citas de varias líneas: todo quedaba "sin evidencia" | IDs como enumeración en el esquema; se usa la primera línea de la cita |
| El 7B aprobó un PR con el ITBMS mal calculado | Una llamada por criterio; las tareas salieron de ese contexto |
| Una opinión errónea del modelo produjo `NO CUMPLE` | Solo una prueba fallida produce `NO CUMPLE` |
| El formulario falla en el navegador integrado de la app de Claude | La demo usa Chrome |

## Trazabilidad
Los commits llevan `Co-Authored-By` cuando participó un agente. Los primeros tres commits se hicieron en `main` antes de crear el repositorio remoto; los issues, ramas y PRs se registraron el 16 de diciembre, después de la implementación inicial.

## Lecciones
- Un modelo pequeño no basta como juez: las reglas deterministas y la aprobación humana son las que dan la garantía.
- Las métricas medidas sobre los mismos casos usados para ajustar prompts no son independientes.
