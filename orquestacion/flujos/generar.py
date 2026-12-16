"""Genera revisor_pr.json (flujo de n8n). Editar aquí y volver a ejecutar."""

import json
from pathlib import Path

SERVIDOR = "http://host.docker.internal:8765"
CREDENCIAL = {"httpBearerAuth": {"id": "revisorToken0001", "name": "Token del revisor"}}
ID = "$('Recepción').first().json.id"

nodos: list[dict] = []


def nodo(nombre: str, tipo: str, version: float, parametros: dict, **extra) -> str:
    nodos.append(
        {
            "id": f"nodo-{len(nodos):02d}",
            "name": nombre,
            "type": tipo,
            "typeVersion": version,
            "position": [220 * len(nodos), 0],
            "parameters": parametros,
            **extra,
        }
    )
    return nombre


def http(nombre: str, ruta: str, cuerpo: str | None = None) -> str:
    parametros = {
        "method": "POST",
        "url": f"={SERVIDOR}{ruta}",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpBearerAuth",
        "options": {"timeout": 900000},
    }
    if cuerpo:
        parametros |= {"sendBody": True, "specifyBody": "json", "jsonBody": cuerpo}
    return nodo(nombre, "n8n-nodes-base.httpRequest", 4.2, parametros, credentials=CREDENCIAL)


def mcp(nombre: str, herramienta: str) -> str:
    return nodo(
        nombre,
        "@n8n/n8n-nodes-langchain.mcpClient",
        1.1,
        {
            "serverTransport": "httpStreamable",
            "endpointUrl": f"{SERVIDOR}/mcp",
            "authentication": "bearerAuth",
            "tool": {"__rl": True, "mode": "id", "value": herramienta},
            "inputMode": "json",
            "jsonInput": f"={{{{ JSON.stringify({{ revision_id: {ID} }}) }}}}",
            "options": {"timeout": 300000},
        },
        credentials=CREDENCIAL,
    )


def campo(etiqueta: str, obligatorio: bool = True, **extra) -> dict:
    return {"fieldLabel": etiqueta, "requiredField": obligatorio, **extra}


def lista(*valores: str) -> dict:
    return {"values": [{"option": v} for v in valores]}


secuencia = [
    nodo(
        "Solicitud de revisión",
        "n8n-nodes-base.formTrigger",
        2.2,
        {
            "path": "revisar-pr",
            "formTitle": "Revisar un pull request",
            "formDescription": "El resultado es un veredicto sugerido: la decisión final es de una persona.",
            "formFields": {
                "values": [
                    campo("Repositorio", placeholder="carrito"),
                    campo("Rama base", placeholder="main"),
                    campo("Rama del PR", placeholder="pr/cumple"),
                    campo("Autor"),
                    campo("Descripcion", False, fieldType="textarea"),
                ]
            },
            "options": {
                "respondWithOptions": {
                    "values": {
                        "formSubmittedText": "Revisión en curso. El reporte y el enlace de aprobación quedarán en datos/reportes/."
                    }
                }
            },
        },
        webhookId="revisar-pr",
    ),
    http(
        "Recepción",
        "/revisiones",
        "={{ JSON.stringify({ repo: $json['Repositorio'], rama_base: $json['Rama base'], "
        "rama_pr: $json['Rama del PR'], autor: $json['Autor'], descripcion: $json['Descripcion'] }) }}",
    ),
    mcp("MCP leer diff", "leer_diff"),
    mcp("MCP leer contexto", "leer_contexto"),
    mcp("MCP ejecutar pruebas", "ejecutar_pruebas"),
    mcp("MCP buscar estándares", "buscar_estandares"),
    http("Guardrails", f"/revisiones/{{{{ {ID} }}}}/guardrails"),
    http("Agente especificación y tareas", f"/revisiones/{{{{ {ID} }}}}/agentes/especificacion"),
    http("Agente de pruebas", f"/revisiones/{{{{ {ID} }}}}/agentes/pruebas"),
    http("Agente de estándares", f"/revisiones/{{{{ {ID} }}}}/agentes/estandares"),
    http("Reglas de veredicto", f"/revisiones/{{{{ {ID} }}}}/veredicto"),
    http(
        "Guardar enlace de aprobación",
        f"/revisiones/{{{{ {ID} }}}}/enlace",
        "={{ JSON.stringify({ url: $execution.resumeFormUrl }) }}",
    ),
]

espera = nodo(
    "Aprobación humana",
    "n8n-nodes-base.wait",
    1.1,
    {
        "resume": "form",
        "formTitle": "Aprobar o rechazar el pull request",
        "formDescription": f"=Revisión {{{{ {ID} }}}} · veredicto sugerido: {{{{ $('Reglas de veredicto').first().json.veredicto }}}}. Lee el reporte antes de decidir.",
        "formFields": {
            "values": [
                campo("Usuario"),
                campo("Codigo", fieldType="password"),
                campo("Decision", fieldType="dropdown", fieldOptions=lista("APROBADO", "RECHAZADO")),
                campo("Comentario", False, fieldType="textarea"),
            ]
        },
        "options": {},
    },
    webhookId="aprobar-pr",
)
registrar = http(
    "Registrar decisión",
    f"/revisiones/{{{{ {ID} }}}}/decision",
    "={{ JSON.stringify({ usuario: $json['Usuario'], codigo: $json['Codigo'], "
    "decision: $json['Decision'], comentario: $json['Comentario'] }) }}",
)
autorizada = nodo(
    "¿Decisión registrada?",
    "n8n-nodes-base.if",
    2.2,
    {
        "conditions": {
            "options": {"caseSensitive": True, "typeValidation": "strict", "version": 2},
            "conditions": [
                {
                    "id": "registrada",
                    "leftValue": "={{ $json.registrada }}",
                    "rightValue": "",
                    "operator": {"type": "boolean", "operation": "true", "singleValue": True},
                }
            ],
            "combinator": "and",
        },
        "options": {},
    },
)


def a(destino: str) -> list:
    return [{"node": destino, "type": "main", "index": 0}]


cadena = [*secuencia, espera, registrar, autorizada]
conexiones = {origen: {"main": [a(destino)]} for origen, destino in zip(cadena, cadena[1:])}
# Una decisión no autorizada vuelve a esperar; la revisión nunca se cierra sola.
conexiones[autorizada] = {"main": [[], a(espera)]}

flujo = {
    "id": "revisorPR0000001",
    "name": "Revisor de pull requests",
    "nodes": nodos,
    "connections": conexiones,
    "settings": {"executionOrder": "v1"},
    "active": False,
}
Path(__file__).with_name("revisor_pr.json").write_text(json.dumps(flujo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
