# Servidor MCP

**Capa de la arquitectura:** Herramientas (Python, Streamable HTTP)

## Responsabilidad

- Leer el diff del PR.
- Leer el contexto aprobado solo desde la rama base.
- Ejecutar las pruebas dentro del contenedor de `sandbox/`.
- Buscar estándares con el índice de `rag/`.

## Implementado

- `servidor.py`: servidor en `127.0.0.1` (puerto `REVISOR_PUERTO`, 8765 por defecto). Expone las herramientas MCP en `/mcp` y rutas HTTP para n8n. Todo exige el token `Bearer` de `.env`.
- Herramientas MCP, que reciben el identificador de revisión (`buscar_estandares` acepta además una consulta opcional):
  - `leer_diff`: diff, cambios y alertas de integridad.
  - `leer_contexto`: criterios, tareas, estándares y aprobadores de la rama base.
  - `ejecutar_pruebas`: pruebas del PR y de la base, en el contenedor.
  - `buscar_estandares`: estándares recuperados con `rag/`.
- Rutas HTTP (`POST`): `/revisiones`, `/revisiones/{id}/guardrails`, `/revisiones/{id}/agentes/{nombre}`, `/revisiones/{id}/veredicto`, `/revisiones/{id}/enlace` y `/revisiones/{id}/decision`.
- `herramientas/pruebas.py`: ejecuta pytest en el contenedor de `sandbox/` y devuelve los casos y la salida.
