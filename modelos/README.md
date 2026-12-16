# Modelos

**Capa de la arquitectura:** Modelos (Ollama local)

## Responsabilidad

- LLM propuesto: `qwen2.5-coder:7b`.
- Embeddings propuestos: `nomic-embed-text`.

## Implementado

- `orquestacion/config.py`: lee `MODELO_LLM`, `MODELO_EMBEDDINGS` y `OLLAMA_URL` del entorno o de `.env`. Por defecto usa los modelos de arriba y `http://127.0.0.1:11434`.
- `agentes/ejecutor.py`: llamadas a `/api/chat` para los agentes.
- `rag/indice.py`: llamadas a `/api/embed` para los estándares y la consulta.
