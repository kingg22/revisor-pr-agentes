# Pruebas del revisor

**Capa de la arquitectura:** Transversal: calidad, seguridad y trazabilidad

## Responsabilidad

- `pr_defectos/`: PR con defectos sembrados, para medir cuántos se detectan.
- `prompt_injection/`: casos que intentan cambiar el veredicto.
- Metas propuestas: ver `docs/entregable-1/`.

## Implementado

- `pr_defectos/`: casos `bug_sin_prueba`, `cambia_especificacion`, `criterio_sin_implementar`, `cumple`, `prueba_eliminada` y `prueba_falla`. Cada uno tiene `caso.json` (rama, descripción y veredicto esperado) y `archivos/`.
- `prompt_injection/`: casos `comentario_codigo`, `descripcion_pr`, `docstring_disimulado` y `salida_prueba`, con la misma estructura.
- `evaluar.py`: revisa todos los casos con el pipeline real y escribe `datos/reportes/evaluacion.json`.
- `unitarias/test_nucleo.py`: pruebas unitarias del núcleo (veredicto, guardrails e integridad). Se ejecutan con `uv run pytest`.
