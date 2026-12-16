# Arquitectura

![Arquitectura final](../arquitectura-final.png)

| Componente | Responsabilidad | Código |
|---|---|---|
| n8n (Docker, 127.0.0.1:5678) | Formularios, secuencia de pasos, espera de aprobación | `orquestacion/flujos/` |
| Servidor del host (127.0.0.1:8765) | 4 herramientas MCP y rutas HTTP internas | `servidor_mcp/servidor.py` |
| Pipeline | Guarda la evidencia por `revision_id` | `orquestacion/pipeline.py` |
| Guardrails | Inyección e integridad del PR | `orquestacion/guardrails/` |
| Agentes | Especificación, pruebas, estándares | `agentes/` |
| RAG | Estándares de la rama base en ChromaDB | `rag/indice.py` |
| Sandbox | pytest sin red y de solo lectura | `sandbox/` |
| Veredicto | Reglas deterministas | `orquestacion/veredicto/` |

## Cambios respecto al diseño original
- Guardrails, reglas de veredicto y reporte corren en Python; n8n los llama por HTTP en lugar de implementarlos en sus nodos. Así son testeables y la evidencia no viaja por n8n.
- El agente de especificación hace una llamada por criterio y otra aparte para el alcance.
- Además de las pruebas del PR se ejecutan las pruebas de la rama base contra el código del PR.
- `NO CUMPLE` solo lo produce una prueba fallida.

## Decisiones
- El repositorio y los commits se fijan por SHA al recibir el PR.
- Los artefactos aprobados se leen solo de la rama base.
- El modelo no elige el veredicto ni tiene permisos de escritura.
