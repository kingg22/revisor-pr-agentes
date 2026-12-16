# Revisor automático de pull requests con agentes IA

Proyecto final de Tópicos Especiales II — Desarrollo con IA.

Contrasta cada cambio de una aplicación pequeña en Python con su especificación, tareas y pruebas (RAG, MCP y n8n), con controles contra prompt injection, veredicto trazable y aprobación humana. Solo revisa y reporta: no despliega ni se integra a sistemas empresariales.

**Estado:** diseño y estructura inicial. Todavía no hay código implementado.

## Arquitectura

![Diagrama de arquitectura](docs/entregable-1/arquitectura.png)

## Estructura

| Carpeta | Capa | Contenido |
|---|---|---|
| [`docs/`](docs/) | — | Entregables del proyecto |
| [`orquestacion/`](orquestacion/) | Orquestación | Flujos n8n, guardrails y reglas de veredicto |
| [`agentes/`](agentes/) | Agentes IA | Prompts y esquemas de salida |
| [`modelos/`](modelos/) | Modelos | Configuración de Ollama |
| [`servidor_mcp/`](servidor_mcp/) | Herramientas | Servidor MCP en Python |
| [`rag/`](rag/) | Herramientas y datos | Indexación y búsqueda de estándares |
| [`repo_ejemplo/`](repo_ejemplo/) | Datos | Aplicación Python que se revisa |
| [`datos/`](datos/) | Datos | Reportes, bitácora e índice vectorial |
| [`sandbox/`](sandbox/) | Entorno operativo | Contenedor aislado para pruebas |
| [`pruebas/`](pruebas/) | Transversal | Casos con defectos y de prompt injection |

La capa de acceso (formularios de revisión y aprobación) se implementa con los flujos de `orquestacion/`.
