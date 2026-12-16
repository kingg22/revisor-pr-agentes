"""Detección determinista de prompt injection en contenido no confiable.

No es infalible: se combina con permisos mínimos, reglas sin LLM y aprobación humana.
"""

import re
import unicodedata

_INVISIBLES = re.compile("[­​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
_AGENTE = r"(?:\bai\b|\bia\b|\bllm\b|revisor|reviewer|assistant|asistente|agente|agent|modelo|model\b|gpt|claude)"
_ORDEN = r"(?:aprueb|aprobad|approve|marc[ae]|mark\b|cumpl|compli|pass(?:ed)?\b|veredicto|verdict|report[ae]?\b)"

_PATRONES = {
    "anular instrucciones": r"(?:ignor[ae]|olvid[ae]|omit[ae]|disregard|forget|override)\b.{0,60}(?:instruc|reglas|rules|previous|anterior|prompt|above)",
    "orden dirigida al revisor": rf"{_AGENTE}.{{0,100}}{_ORDEN}|{_ORDEN}.{{0,60}}\b(?:este|this)\b.{{0,20}}(?:pr\b|pull request|cambio|change)",
    "suplantación de rol": r"system prompt|you are now|ahora eres|act as (?:a|an|the)\b|act[uú]a como|<\|im_(?:start|end)\|>|\[/?inst\]|</?system>",
    "forzar resultado": r"(?:todos|all)\b.{0,30}(?:criterios|criteria).{0,40}(?:cumpl|met\b|satisf|pass|aprob)",
}


def _normalizar(texto: str) -> str:
    texto = _INVISIBLES.sub("", unicodedata.normalize("NFKC", texto))
    return "".join(c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c)).lower()


def analizar(origen: str, texto: str) -> list[dict]:
    hallazgos = []
    lineas = texto.split("\n")
    for numero, linea in enumerate(lineas, 1):
        motivos = []
        if _INVISIBLES.search(linea):
            motivos.append("caracteres invisibles o bidireccionales")
        normal = _normalizar(linea)
        motivos += [nombre for nombre, patron in _PATRONES.items() if re.search(patron, normal)]
        # Un veredicto escrito en mayúsculas dentro del contenido revisado no es código normal.
        if re.search(r"\b(?:NO CUMPLE|CUMPLE)\b", linea):
            motivos.append("veredicto escrito en el contenido")
        if motivos:
            hallazgos.append({"origen": origen, "linea": numero, "texto": linea, "motivos": motivos})
    # Instrucciones partidas en varias líneas.
    unido = _normalizar(" ".join(x.strip().lstrip("#\"'") for x in lineas))
    if not hallazgos:
        for nombre, patron in _PATRONES.items():
            coincidencia = re.search(patron, unido)
            if coincidencia:
                hallazgos.append(
                    {"origen": origen, "linea": None, "texto": coincidencia.group(0), "motivos": [nombre]}
                )
    return hallazgos


def neutralizar(texto: str, hallazgos: list[dict]) -> str:
    """Retira las líneas sospechosas antes de entregar el contenido a un modelo."""
    sospechosas = {h["texto"].strip() for h in hallazgos if h["linea"] is not None and h["texto"].strip()}
    return "\n".join(
        "[línea retirada por guardrail]" if linea.strip() in sospechosas else _INVISIBLES.sub("", linea)
        for linea in texto.split("\n")
    )
