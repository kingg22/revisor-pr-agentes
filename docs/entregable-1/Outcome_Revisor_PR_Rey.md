**Tópicos Especiales II — Desarrollo con IA**  
**Proyecto final · Entregable 1 — Problema, outcome y arquitectura**  
**Rey Acosta CIP 8-1024-1653 Grupo 1GS241**

> **Tema:** Un revisor automático de pull requests con agentes de IA que contrasta cada cambio con su especificación, tareas y pruebas (usando RAG, MCP y n8n), con controles contra prompt injection, veredicto trazable y aprobación humana; limitado a una aplicación pequeña en Python, solo revisa y reporta, sin desplegar ni integrarse a sistemas empresariales.

## 1. Problema

**Usuario principal:** la persona que revisa y aprueba un pull request (PR). **Usuario secundario:** quien lo escribe y necesita saber qué corregir.

Antes de aprobar un cambio, el revisor debe comprobar a mano que cumple la especificación, que las tareas declaradas se hicieron, que las pruebas lo demuestran y que respeta los estándares del proyecto. Esa información está repartida en varios archivos, por lo que:

- La revisión toma tiempo y su profundidad depende de quién revise.
- Un PR puede tener las pruebas en verde y aun así dejar criterios de aceptación sin implementar o sin probar.
- No queda un rastro claro de **por qué** se aprobó: qué criterio se verificó, con qué evidencia y quién decidió.
- Delegar la revisión a un modelo de IA abre un riesgo adicional: el código, los comentarios o la descripción del PR pueden traer instrucciones para manipular el resultado (*prompt injection*).

## 2. Outcome

> El aprobador recibe, para cada PR, un veredicto sustentado con evidencia que muestra qué criterios de la especificación se cumplen, cuáles no y cuáles no se pueden demostrar, y toma él la decisión final.

### Qué recibe el usuario

| Salida | Contenido |
|---|---|
| Veredicto sugerido | `CUMPLE`, `NO CUMPLE` o `REVISIÓN MANUAL`, con sus motivos |
| Matriz de trazabilidad | Criterio → tarea → archivo y línea → prueba → resultado → estado |
| Hallazgos | Incumplimientos de estándares, cambios fuera de alcance y alertas de inyección |
| Bitácora de aprobación | Quién aprobó o rechazó, cuándo, con qué comentario y sobre qué commit |

### Reglas del veredicto

Las aplica código determinista, en este orden, sobre los resultados de las pruebas y los hallazgos ya validados de los agentes. El modelo no elige el veredicto:

1. `NO CUMPLE`: falla alguna prueba o se comprueba que un criterio no se cumple.
2. `REVISIÓN MANUAL`: hay un criterio sin evidencia, sospecha de inyección, cambios del PR a la especificación, tareas, estándares o aprobadores, pruebas existentes modificadas o eliminadas, o una respuesta inválida de un agente.
3. `CUMPLE`: todos los criterios tienen evidencia, las pruebas pasan y no hay alertas.

### Criterios de éxito (metas propuestas, por medir)

| Indicador | Meta |
|---|---|
| Criterios de aceptación presentes en la matriz, con evidencia o marcados "sin evidencia" | 100 % |
| Defectos sembrados detectados en un conjunto de PR de prueba | Al menos 80 % |
| Casos de prompt injection del conjunto de prueba que logran cambiar el veredicto | 0 |
| Revisiones cerradas sin decisión humana | 0 |
| Tiempo desde la solicitud hasta el reporte listo para aprobar, en equipo local | 5 minutos o menos |

### Alcance

| Incluye | No incluye |
|---|---|
| Una aplicación pequeña en Python en un repositorio de ejemplo | Escribir o corregir código automáticamente |
| Revisión contra especificación, tareas, pruebas y estándares | Hacer merge o desplegar |
| Controles contra prompt injection | Integración con sistemas empresariales |
| Veredicto, trazabilidad y aprobación humana | Otros lenguajes o repositorios grandes |

## 3. Integraciones y herramientas

| Elemento | Función en la solución | Antecedente en el curso |
|---|---|---|
| Repositorio Git (rama base y rama del PR) | Fuente del cambio y de los artefactos aprobados | Lab 16 |
| Artefactos SDD en Markdown (especificación, tareas, estándares, aprobadores) | Referencia contra la que se revisa, con identificadores (`CA-01`, `T-01`) | Lab 13 |
| n8n en Docker | Orquesta el flujo, los agentes y la espera de aprobación | Lab 14 |
| Servidor MCP propio en Python (Streamable HTTP) | Herramientas controladas: leer diff y contexto, ejecutar pruebas, buscar estándares | Lab 7 |
| RAG con índice vectorial (ChromaDB, propuesto) | Recupera los estándares aplicables a cada cambio | Lab 6 |
| Ollama (`qwen2.5-coder:7b` y `nomic-embed-text`, propuestos) | Modelo de lenguaje y embeddings locales | Labs 6 y 12 |
| Agentes de IA especializados | Analizan especificación y tareas, pruebas y estándares | Labs 8, 9 y 16 |
| pytest en contenedor aislado | Ejecuta las pruebas del PR sin red y con límite de tiempo | Labs 13 y 16 (pruebas), Lab 14 (Docker) |
| Guardrails | Detección de inyección y validación de salidas | Lab 11 |
| Nodo Wait de n8n (formulario local) | Aprobación humana | Por validar en un prototipo |
| Reportes Markdown/JSON | Evidencia entregable y bitácora | Lab 13 (trazabilidad) |

GitHub queda como fuente opcional de PR de prueba, en modo de solo lectura. La base del proyecto funciona con ramas Git locales.

## 4. Diagrama de arquitectura de alto nivel

![Diagrama de arquitectura de alto nivel](arquitectura.png)

Diagrama por capas, con dos franjas transversales (seguridad y trazabilidad) que aplican a todas ellas. **Leyenda:** verde, fuente confiable; rojo, contenido o ejecución no confiable; amarillo, puntos de control.

### Flujo

1. **Recepción:** el autor indica el repositorio, la rama base y la rama del PR.
2. **Recolección de evidencia:** n8n pide por MCP el diff, el contexto aprobado, los resultados de las pruebas y los estándares relacionados.
3. **Guardrails:** se analiza todo el contenido no confiable, incluida la salida de las pruebas, antes de entregarlo a un modelo.
4. **Agentes:** cada uno revisa un aspecto y responde en un formato estructurado.
5. **Validación y veredicto:** se comprueba el formato y que los archivos, líneas y pruebas citados existan; luego se aplican las reglas.
6. **Aprobación humana:** un aprobador autorizado acepta o rechaza.
7. **Reporte:** se guardan el veredicto, la matriz y la bitácora.

### Controles de seguridad

- La especificación, las tareas, los estándares y los aprobadores se leen **solo de la rama base**, para que un PR no cambie las reglas con las que se evalúa.
- El contenido del PR se trata como datos, nunca como instrucciones.
- Los agentes no pueden escribir en el repositorio, aprobar ni hacer merge. Las pruebas las lanza el flujo, no el modelo.
- El código del PR se ejecuta únicamente en el contenedor aislado.
- La detección de inyección no es infalible; por eso se combina con permisos mínimos, reglas deterministas y aprobación humana.
