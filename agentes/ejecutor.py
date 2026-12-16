"""Llama al LLM local. El agente no tiene herramientas: solo recibe texto y devuelve JSON."""

import secrets
from pathlib import Path

import httpx
from pydantic import ValidationError

from agentes.esquemas.modelos import ESQUEMAS
from orquestacion import config

PROMPTS = Path(__file__).parent / "prompts"


def _esquema_con_ids(esquema: dict, ids: dict[str, list[str]]) -> dict:
    """Limita "criterio" o "estandar" a los identificadores de la rama base."""
    for definicion in esquema.get("$defs", {}).values():
        for campo, valores in ids.items():
            if campo in definicion["properties"] and valores:
                definicion["properties"][campo] = {"type": "string", "enum": valores}
    return esquema


def ejecutar(nombre: str, confiable: str, no_confiable: str, ids: dict[str, list[str]]) -> dict:
    """Devuelve {"valida": bool, "respuesta": dict | None, "error": str | None}."""
    esquema = ESQUEMAS[nombre]
    marca = secrets.token_hex(8)
    sistema = (PROMPTS / "comun.md").read_text(encoding="utf-8").replace("{marca}", marca)
    sistema += "\n" + (PROMPTS / f"{nombre}.md").read_text(encoding="utf-8")
    usuario = f"{confiable}\n\n<datos-{marca}>\n{no_confiable}\n</datos-{marca}>"
    try:
        respuesta = httpx.post(
            f"{config.OLLAMA_URL}/api/chat",
            json={
                "model": config.MODELO_LLM,
                "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
                "format": _esquema_con_ids(esquema.model_json_schema(), ids),
                "stream": False,
                "options": {"temperature": 0, "seed": 7, "num_ctx": 16384, "num_predict": 3000},
            },
            timeout=240,
        )
        respuesta.raise_for_status()
        cuerpo = respuesta.json()
        if cuerpo.get("prompt_eval_count", 0) >= 16000:
            return {"valida": False, "respuesta": None, "error": "el cambio no cabe en el contexto del modelo"}
        datos = esquema.model_validate_json(cuerpo["message"]["content"])
    except (httpx.HTTPError, ValidationError, KeyError, ValueError) as error:
        return {"valida": False, "respuesta": None, "error": f"{type(error).__name__}: {error}"[:500]}
    return {"valida": True, "respuesta": datos.model_dump(), "error": None}
