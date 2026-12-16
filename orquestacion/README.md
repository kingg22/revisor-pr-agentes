# Orquestación

**Capa de la arquitectura:** Orquestación (n8n en Docker)

## Responsabilidad

- Flujo: recepción, recolección de evidencia, guardrails, agentes, veredicto, aprobación y reporte.
- `flujos/`: workflows de n8n exportados en JSON, sin credenciales.
- `guardrails/`: detección de prompt injection y validación de salidas.
- `veredicto/`: reglas deterministas (`CUMPLE`, `NO CUMPLE`, `REVISIÓN MANUAL`).

## Implementado

- `pipeline.py`: pasos de una revisión (crear, leer diff, contexto, pruebas, estándares, guardrails, agentes, veredicto, enlace y decisión). Cada revisión tiene un identificador y su evidencia se guarda en `datos/reportes/`.
- `revisar.py`: línea de comandos que ejecuta todos los pasos sobre una rama.
- `config.py`: variables de entorno, lectura de `.env`, repositorios permitidos (`REPOS_PERMITIDOS`) y códigos de aprobadores.
- `contexto.py`: lee especificación, tareas, estándares y aprobadores desde la rama base, por SHA. Lista los artefactos protegidos.
- `gitrepo.py`: lectura de Git sin checkout (árboles, blobs, diff y ramas validadas).
- `preparar.py`: genera `.env` (token y códigos de prueba) y la credencial de n8n.
- `instalar_flujo.sh`: levanta n8n con Docker Compose, importa credencial y flujo, y publica el flujo.
- `flujos/generar.py`: genera `flujos/revisor_pr.json`, el flujo de n8n (formulario, recepción, herramientas MCP, guardrails, agentes, veredicto, espera de aprobación y registro de decisión).
- `guardrails/inyeccion.py`: detección de prompt injection por patrones y neutralización de líneas sospechosas antes de enviarlas al modelo.
- `guardrails/integridad.py`: alertas por cambios en artefactos aprobados, en la configuración de pruebas, por enlaces simbólicos y por pruebas modificadas o eliminadas.
- `veredicto/reglas.py`: veredicto determinista y matriz de trazabilidad.
- `veredicto/validacion.py`: comprueba que la línea citada por un agente exista en el archivo.
