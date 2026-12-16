"""Artefactos aprobados. Se leen SOLO desde el SHA de la rama base."""

import re
from pathlib import Path

from orquestacion import gitrepo

PROTEGIDOS = ("especificacion.md", "tareas.md", "estandares.md", "aprobadores.md")


def _secciones(texto: str, prefijo: str) -> list[dict]:
    patron = re.compile(rf"^##\s+({prefijo}-\d+)\s*[—:-]?\s*(.*)$", re.M)
    marcas = list(patron.finditer(texto))
    return [
        {
            "id": m.group(1),
            "titulo": m.group(2).strip(),
            "texto": texto[m.end() : marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)].strip(),
        }
        for i, m in enumerate(marcas)
    ]


def leer(repo: Path, sha_base: str) -> dict:
    textos = {n: gitrepo.leer_texto(repo, sha_base, n) or "" for n in PROTEGIDOS}
    criterios = _secciones(textos["especificacion.md"], "CA")
    if not criterios:
        raise gitrepo.ErrorRepositorio("La rama base no tiene criterios CA-xx en especificacion.md.")
    tareas = [
        {"id": t, "criterio": c, "texto": d.strip()}
        for t, c, d in re.findall(r"^-\s*(T-\d+)\s*\((CA-\d+)\)\s*:\s*(.*)$", textos["tareas.md"], re.M)
    ]
    aprobadores = [
        {"usuario": u, "nombre": n.strip()}
        for u, n in re.findall(
            r"^-\s*usuario:\s*([\w.-]+)\s*\|\s*nombre:\s*(.+)$", textos["aprobadores.md"], re.M
        )
    ]
    return {
        "criterios": criterios,
        "tareas": tareas,
        "estandares": _secciones(textos["estandares.md"], "EST"),
        "aprobadores": aprobadores,
    }
