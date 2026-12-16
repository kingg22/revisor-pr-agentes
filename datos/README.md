# Datos generados

**Capa de la arquitectura:** Datos

## Responsabilidad

- `reportes/`: veredictos, matrices y bitácora (Markdown / JSON).
- `chroma/`: índice vectorial local.
- El contenido generado no se versiona.

## Implementado

- `reportes/<id>/estado.json`: evidencia y resultado de cada paso de la revisión (`orquestacion/pipeline.py`).
- `reportes/<id>/reporte.md`: veredicto, motivos, matriz de trazabilidad, hallazgos y decisión humana (`orquestacion/reporte.py`). Al final incluye el enlace de aprobación.
- `reportes/<id>/aprobacion.url`: enlace del formulario de aprobación.
- `reportes/bitacora.jsonl`: un evento por línea (revisión creada, veredicto, decisión o decisión rechazada).
- `reportes/evaluacion.json`: resultado de `pruebas/evaluar.py`.
- `chroma/`: colecciones de estándares por SHA de la rama base (`rag/indice.py`).
