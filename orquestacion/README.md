# Orquestación

**Capa de la arquitectura:** Orquestación (n8n en Docker)

## Responsabilidad

- Flujo: recepción, recolección de evidencia, guardrails, agentes, veredicto, aprobación y reporte.
- `flujos/`: workflows de n8n exportados en JSON, sin credenciales.
- `guardrails/`: detección de prompt injection y validación de salidas.
- `veredicto/`: reglas deterministas (`CUMPLE`, `NO CUMPLE`, `REVISIÓN MANUAL`).

## Pendiente

- [ ] Prototipo: n8n llama al servidor MCP y espera la aprobación (nodo Wait).
- [ ] Decidir si guardrails y reglas van en nodos de n8n o en código Python.
