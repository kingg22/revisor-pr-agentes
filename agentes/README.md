# Agentes IA

**Capa de la arquitectura:** Agentes IA

## Responsabilidad

- Agente de especificación y tareas, agente de pruebas y agente de estándares.
- Sin permisos de escritura; reciben el contenido del PR como datos.
- `prompts/`: instrucciones de cada agente.
- `esquemas/`: formato JSON de sus respuestas.

## Implementado

- `ejecutor.py`: llama a Ollama (`/api/chat`) con temperatura 0 y salida forzada al esquema JSON del agente. Valida la respuesta; si no es válida, la marca como inválida en lugar de usarla. No tiene herramientas.
- `esquemas/modelos.py`: esquemas Pydantic de las respuestas de especificación, alcance, pruebas y estándares.
- `prompts/comun.md`: reglas comunes; el contenido del PR va entre marcas aleatorias de datos.
- `prompts/especificacion.md`, `prompts/alcance.md`, `prompts/pruebas.md`, `prompts/estandares.md`: prompt de cada agente.
