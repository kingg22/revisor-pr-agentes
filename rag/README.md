# RAG

**Capa de la arquitectura:** Herramientas y datos

## Responsabilidad

- Fragmentar e indexar los estándares de la rama base.
- Recuperar los estándares aplicables a un cambio (ChromaDB, propuesto).

## Implementado

- `indice.py`: un fragmento por estándar (`EST-xx`), con embeddings de Ollama guardados en ChromaDB en `datos/chroma/`. Hay una colección por SHA de la rama base.
- `buscar()`: devuelve los 5 estándares más cercanos a la consulta. Se llama desde `pipeline.buscar_estandares`, con el diff como consulta si no se indica otra.
