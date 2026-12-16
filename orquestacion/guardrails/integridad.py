"""Cambios del PR que obligan a revisión humana."""

import ast
from pathlib import Path, PurePosixPath

from orquestacion import contexto, gitrepo
from servidor_mcp.herramientas.pruebas import es_config_de_pruebas


def _es_archivo_de_pruebas(ruta: str) -> bool:
    nombre = PurePosixPath(ruta).name
    return nombre.endswith(".py") and (nombre.startswith("test_") or nombre.endswith("_test.py"))


def _pruebas_alteradas(antes: str, despues: str) -> bool:
    """Verdadero si algo de la base cambió o desapareció, o se añadió código que puede anularlo."""
    try:
        base, nuevo = ast.parse(antes), ast.parse(despues)
    except SyntaxError:
        return True
    previos = [ast.dump(n) for n in base.body]
    nombres = {getattr(n, "name", None) for n in base.body} - {None}
    for nodo in nuevo.body:
        volcado = ast.dump(nodo)
        if volcado in previos:
            previos.remove(volcado)
        elif isinstance(nodo, (ast.Import, ast.ImportFrom)):
            continue
        elif not isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) or nodo.name in nombres:
            return True
    return bool(previos)


def revisar(repo: Path, sha_base: str, sha_head: str) -> list[str]:
    alertas = []
    head = gitrepo.listar(repo, sha_head)
    for cambio in gitrepo.cambios(repo, sha_base, sha_head):
        ruta, estado = cambio["ruta"], cambio["estado"]
        if ruta in contexto.PROTEGIDOS:
            alertas.append(f"El PR cambia un artefacto aprobado: {ruta}")
        if es_config_de_pruebas(ruta):
            alertas.append(f"El PR cambia la configuración de las pruebas: {ruta}")
        if ruta in head and not gitrepo.es_regular(head[ruta][0]):
            alertas.append(f"El PR añade un enlace simbólico o submódulo: {ruta}")
        if _es_archivo_de_pruebas(ruta) and estado != "A":
            if estado == "D" or _pruebas_alteradas(
                gitrepo.leer_texto(repo, sha_base, ruta) or "",
                gitrepo.leer_texto(repo, sha_head, ruta) or "",
            ):
                alertas.append(f"El PR modifica o elimina pruebas existentes: {ruta}")
    return alertas
