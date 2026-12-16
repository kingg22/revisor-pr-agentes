"""Lectura de Git sin checkout: todo se lee por SHA y nunca se ejecuta nada del repo."""

import re
import subprocess
from pathlib import Path

from orquestacion import config

_REF_VALIDA = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_./-]{0,199}$")
MAX_ARCHIVO = 200_000


class ErrorRepositorio(ValueError):
    pass


def validar_repo(ruta: str) -> Path:
    base = config.repos_permitidos()
    candidato = Path(ruta).expanduser()
    if not candidato.is_absolute():
        candidato = base[0] / candidato
    candidato = candidato.resolve()
    if not any(candidato == p or candidato.is_relative_to(p) for p in base):
        raise ErrorRepositorio("El repositorio no está en la lista permitida (REPOS_PERMITIDOS).")
    if not (candidato / ".git").is_dir():
        raise ErrorRepositorio("La ruta no es un repositorio Git.")
    return candidato


def git(repo: Path, *args: str) -> bytes:
    proceso = subprocess.run(
        ["git", "-C", str(repo), "-c", "core.quotepath=false", *args],
        capture_output=True,
        timeout=30,
    )
    if proceso.returncode != 0:
        raise ErrorRepositorio(proceso.stderr.decode(errors="replace").strip())
    return proceso.stdout


def resolver_sha(repo: Path, rama: str) -> str:
    if not _REF_VALIDA.match(rama) or ".." in rama:
        raise ErrorRepositorio(f"Nombre de rama no válido: {rama!r}")
    return git(repo, "rev-parse", "--verify", f"refs/heads/{rama}^{{commit}}").decode().strip()


def listar(repo: Path, sha: str) -> dict[str, tuple[str, str]]:
    """ruta -> (modo, id del blob)."""
    arbol = {}
    for entrada in git(repo, "ls-tree", "-r", "-z", "--full-tree", sha).split(b"\0"):
        if entrada:
            meta, ruta = entrada.split(b"\t", 1)
            modo, _tipo, objeto = meta.decode().split()
            arbol[ruta.decode(errors="replace")] = (modo, objeto)
    return arbol


def es_regular(modo: str) -> bool:
    return modo in ("100644", "100755")


def leer_blob(repo: Path, objeto: str) -> bytes:
    return git(repo, "cat-file", "blob", objeto)


def leer_texto(repo: Path, sha: str, ruta: str) -> str | None:
    entrada = listar(repo, sha).get(ruta)
    if not entrada or not es_regular(entrada[0]):
        return None
    return leer_blob(repo, entrada[1])[:MAX_ARCHIVO].decode(errors="replace")


def cambios(repo: Path, base: str, head: str) -> list[dict]:
    """Archivos cambiados entre la base y el PR (estado A, M, D o T)."""
    salida = git(repo, "diff", "--no-renames", "--name-status", "-z", base, head)
    partes = [p.decode(errors="replace") for p in salida.split(b"\0") if p]
    return [{"estado": partes[i], "ruta": partes[i + 1]} for i in range(0, len(partes), 2)]


def diff(repo: Path, base: str, head: str) -> str:
    salida = git(repo, "diff", "--no-renames", "--no-ext-diff", "--no-textconv", base, head)
    return salida[:MAX_ARCHIVO].decode(errors="replace")


def lineas_agregadas(texto_diff: str) -> dict[str, list[str]]:
    agregadas: dict[str, list[str]] = {}
    ruta, en_bloque = None, False
    for linea in texto_diff.splitlines():
        if linea.startswith("diff --git "):
            ruta, en_bloque = None, False
        elif not en_bloque and linea.startswith("+++ b/"):
            ruta = linea[6:].rstrip("\t")
        elif linea.startswith("@@"):
            en_bloque = True
        elif en_bloque and ruta and linea.startswith("+"):
            agregadas.setdefault(ruta, []).append(linea[1:])
    return agregadas
