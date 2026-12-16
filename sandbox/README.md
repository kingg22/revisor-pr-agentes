# Contenedor de pruebas

**Capa de la arquitectura:** Entorno operativo

## Responsabilidad

- Ejecutar pytest sobre el código del PR sin red y con límite de tiempo y recursos.

## Implementado

- `Dockerfile`: imagen `python:3.12-alpine` con pytest 8.4.2, usuario sin privilegios y `ejecutar.py` como punto de entrada. La imagen se construye como `revisor-sandbox:1`.
- `ejecutar.py`: corre pytest sobre `/src`, con límite de tiempo, y emite el código de salida, la salida y el informe JUnit en una sola línea marcada. La marca llega por stdin para que el código del PR no pueda imitarla.
- El lanzamiento del contenedor está en `servidor_mcp/herramientas/pruebas.py`: `--network none`, sistema de archivos de solo lectura, sin capacidades, límites de memoria, CPU y procesos, y el árbol del PR montado en solo lectura. Tiene un tiempo límite de 60 s.
