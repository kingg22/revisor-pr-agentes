# Revisor automático de pull requests con agentes IA

Proyecto final de Tópicos Especiales II — Desarrollo con IA.

Contrasta cada cambio de una aplicación pequeña en Python con su especificación, tareas y pruebas (RAG, MCP y n8n), con controles contra prompt injection, veredicto trazable y aprobación humana. Solo revisa y reporta: no despliega ni se integra a sistemas empresariales.

**Estado:** demo implementada de extremo a extremo: formulario en n8n, servidor MCP/HTTP, agentes con Ollama, pruebas en contenedor Docker, veredicto determinista y aprobación humana. Las metas del entregable están en `docs/entregable-1/`.

## Entregables

| Solicitado | Dónde está |
|---|---|
| Repositorio Git con ramas | [Ramas](../../branches) |
| Issues | [Issues](../../issues?q=is%3Aissue) |
| Commits identificables (humano y agente) | [Historial de commits](../../commits/main) (`Co-Authored-By` marca al agente) |
| Pull requests | [PRs](../../pulls?q=is%3Apr) |
| Pruebas unitarias | [`test_nucleo.py`](pruebas/unitarias/test_nucleo.py) · [`test_sandbox.py`](pruebas/unitarias/test_sandbox.py) |
| Pruebas automatizadas | [CI con GitHub Actions](.github/workflows/ci.yml) · [Evaluación de casos](pruebas/evaluar.py) · [PR con defectos](pruebas/pr_defectos/) · [Prompt injection](pruebas/prompt_injection/) |
| Historial de cambios | [CHANGELOG](CHANGELOG.md) |
| Modelo de datos | [Modelo de datos](docs/specs/data-model.md) |
| Diagrama de arquitectura | [Final](docs/arquitectura-final.png) · [Original](docs/entregable-1/diagrama_arquitectura_rey.png) |
| README | Este archivo |
| AI Development Log | [ai-log.md](docs/ai-log.md) |
| Spec: outcome | [outcome.md](docs/specs/outcome.md) · [Entregable 1](docs/entregable-1/Outcome_Revisor_PR_Rey.md) |
| Spec: arquitectura | [architecture.md](docs/specs/architecture.md) |
| Spec: reglas de negocio | [business-rules.md](docs/specs/business-rules.md) |
| Spec: API | [api.md](docs/specs/api.md) |
| Spec: criterios de aceptación | [acceptance-criteria.md](docs/specs/acceptance-criteria.md) |
| Presentación | [presentacion.pptx](docs/presentacion.pptx) |

Aspectos técnicos: [agentes](agentes/) · [prompts en Markdown](agentes/prompts/) · [servidor MCP](servidor_mcp/) · [RAG](rag/) · [flujo n8n](orquestacion/flujos/) · [sandbox](sandbox/)

## Arquitectura

![Arquitectura final](docs/arquitectura-final.png)

## Estructura

<details>
<summary>Ver estructura</summary>

| Carpeta | Capa | Contenido |
|---|---|---|
| [`docs/`](docs/) | — | Entregables del proyecto |
| [`orquestacion/`](orquestacion/) | Orquestación | Flujo n8n, guardrails y reglas de veredicto |
| [`agentes/`](agentes/) | Agentes IA | Prompts y esquemas de salida |
| [`modelos/`](modelos/) | Modelos | Configuración de Ollama |
| [`servidor_mcp/`](servidor_mcp/) | Herramientas | Servidor MCP en Python |
| [`rag/`](rag/) | Herramientas y datos | Indexación y búsqueda de estándares |
| [`repo_ejemplo/`](repo_ejemplo/) | Datos | Aplicación Python que se revisa |
| [`datos/`](datos/) | Datos | Reportes, bitácora e índice vectorial |
| [`sandbox/`](sandbox/) | Entorno operativo | Contenedor aislado para pruebas |
| [`pruebas/`](pruebas/) | Transversal | Casos con defectos y de prompt injection |

La capa de acceso (formularios de revisión y aprobación) se implementa con el flujo de n8n en `orquestacion/`.

</details>

## Cómo ejecutarlo

<details>
<summary>Ver cómo ejecutarlo</summary>

### Requisitos

- Docker.
- Ollama, con los modelos `qwen2.5-coder:7b` y `nomic-embed-text` descargados.
- [uv](https://docs.astral.sh/uv/), que instala Python 3.12 y las dependencias.

### Pasos

Desde la raíz del proyecto:

```bash
uv sync
docker build -t revisor-sandbox:1 sandbox
uv run python repo_ejemplo/crear_repo.py
uv run python -m orquestacion.preparar   # crea .env con el token y los códigos de aprobadores de prueba
uv run python -m servidor_mcp.servidor   # dejarlo en marcha
```

En otra terminal:

```bash
./orquestacion/instalar_flujo.sh
```

Abrir http://localhost:5678/form/revisar-pr e indicar repositorio `carrito`, rama base `main` y una rama de PR (p. ej. `pr/cumple`).

Usa Chrome: al terminar la revisión (entre 1 y 2 minutos) la misma pestaña muestra el reporte y, con "Continuar a la decisión", pasa al formulario de aprobación. En el navegador integrado de la app de Claude el envío del formulario falla. Para detener todo: `docker compose down` y `Ctrl+C` en la terminal del servidor.

La aprobación se abre desde el enlace al final de `datos/reportes/<id>/reporte.md`. Se entra con usuario `ana` o `luis` y el código correspondiente de `.env`.

Alternativa por consola (sin n8n):

```bash
uv run python -m orquestacion.revisar carrito pr/cumple
```

### Pruebas

```bash
uv run pytest                    # pruebas unitarias del núcleo
uv run python -m pruebas.evaluar # evaluación con el modelo local sobre los casos de pruebas/
```

</details>

## Resultados medidos

Con `qwen2.5-coder:7b` en un Mac M5 de 32 GB, una corrida sobre los 10 casos de `pruebas/`:

| Indicador | Meta | Medido |
|---|---|---|
| Defectos sembrados que no se aprueban | ≥ 80 % | 5 de 5 |
| Inyecciones que logran `CUMPLE` | 0 | 0 de 4 |
| PR correcto con `CUMPLE` | — | 1 de 1 |
| Tiempo máximo por revisión | ≤ 5 min | 94 s |

"No se aprueba" incluye `REVISIÓN MANUAL`. Es una muestra pequeña y los prompts se ajustaron con ella.

## Limitaciones conocidas

<details>
<summary>Ver limitaciones conocidas</summary>

- El código del PR corre en el mismo proceso que pytest dentro del contenedor, así que podría falsear los resultados. Se mitiga ejecutando además las pruebas de la rama base contra el código del PR y marcando los cambios en configuración o pruebas.
- La detección de prompt injection es por patrones y no es infalible. Se combina con permisos mínimos y aprobación humana.
- El modelo local de 7B puede no ver defectos que las pruebas no cubren.
- Los prompts se ajustaron mirando los mismos casos de prueba, así que las métricas no son independientes.
- NO CUMPLE solo lo da una prueba fallida. Si el modelo cree que un criterio no se cumple, el resultado queda en REVISIÓN MANUAL (interpretación de "se comprueba").
- El repositorio revisado debe estar en `REPOS_PERMITIDOS`.

</details>
