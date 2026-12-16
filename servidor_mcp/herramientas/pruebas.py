"""Ejecuta pytest sobre el código del PR dentro de un contenedor aislado."""

import json
import secrets
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

from orquestacion import config, gitrepo

LIMITE_PYTEST = 60
CONFIG_PYTEST = ("pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg", ".pytest.ini")


def es_config_de_pruebas(ruta: str) -> bool:
    nombre = PurePosixPath(ruta).name
    return nombre in CONFIG_PYTEST or nombre == "conftest.py"


def _es_de_tests(ruta: str) -> bool:
    return ruta.startswith("tests/") or es_config_de_pruebas(ruta)


def _materializar(repo: Path, sha_base: str, sha_head: str, destino: Path, solo_pruebas_base: bool) -> None:
    """Escribe el árbol del PR (solo archivos regulares, sin enlaces simbólicos).

    La configuración de pytest siempre es la de la base. Con solo_pruebas_base,
    también las pruebas: así se ejecutan pruebas confiables contra el código del PR.
    """
    base = gitrepo.listar(repo, sha_base)
    archivos = gitrepo.listar(repo, sha_head)
    reemplazar = _es_de_tests if solo_pruebas_base else (lambda r: PurePosixPath(r).name in CONFIG_PYTEST)
    archivos = {r: v for r, v in archivos.items() if not reemplazar(r)}
    archivos.update({r: v for r, v in base.items() if reemplazar(r)})
    for ruta, (modo, objeto) in archivos.items():
        partes = PurePosixPath(ruta).parts
        if not gitrepo.es_regular(modo) or ".." in partes or ".git" in partes:
            continue
        archivo = destino.joinpath(*partes)
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(gitrepo.leer_blob(repo, objeto))
        archivo.chmod(0o644)
    for carpeta in [destino, *[p for p in destino.rglob("*") if p.is_dir()]]:
        carpeta.chmod(0o755)


def _leer_junit(xml: str) -> list[dict]:
    if not xml or "<!DOCTYPE" in xml or "<!ENTITY" in xml:
        return []
    casos = []
    for caso in ET.fromstring(xml).iter("testcase"):
        estado = "paso"
        for hijo, valor in (("failure", "fallo"), ("error", "fallo"), ("skipped", "omitida")):
            if caso.find(hijo) is not None:
                estado = valor
                break
        casos.append({"nombre": caso.get("name", ""), "modulo": caso.get("classname", ""), "estado": estado})
    return casos


def _correr(carpeta: Path) -> dict:
    marca = f"RESULTADO-{secrets.token_hex(16)}:"
    nombre = f"revisor-{secrets.token_hex(6)}"
    comando = [
        "docker", "run", "--rm", "-i", "--name", nombre,
        "--network", "none", "--read-only", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--pids-limit", "64",
        "--memory", "256m", "--memory-swap", "256m", "--cpus", "1",
        "--tmpfs", "/tmp:rw,size=32m,mode=1777",
        "-v", f"{carpeta}:/src:ro",
        config.IMAGEN_SANDBOX, str(LIMITE_PYTEST),
    ]  # fmt: skip
    try:
        proceso = subprocess.run(
            comando, input=f"{marca}\n".encode(), capture_output=True, timeout=LIMITE_PYTEST + 30
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", nombre], capture_output=True)
        return {"ok": False, "error": "tiempo agotado", "casos": [], "salida": ""}
    for linea in reversed(proceso.stdout.decode(errors="replace").splitlines()):
        if linea.startswith(marca):
            datos = json.loads(linea[len(marca) :])
            casos = _leer_junit(datos["junit"])
            ok = datos["codigo"] == 0 and bool(casos)
            error = None if datos["codigo"] in (0, 1) and casos else f"pytest terminó con código {datos['codigo']}"
            return {"ok": ok, "error": error, "casos": casos, "salida": datos["salida"]}
    detalle = proceso.stderr.decode(errors="replace")[-2000:]
    return {"ok": False, "error": "el contenedor no entregó resultado", "casos": [], "salida": detalle}


def ejecutar(repo: Path, sha_base: str, sha_head: str) -> dict:
    """Corre las pruebas del PR y las pruebas de la base contra el código del PR."""
    resultados = {}
    for clave, solo_base in (("pr", False), ("base", True)):
        with tempfile.TemporaryDirectory(prefix="revisor-") as temporal:
            carpeta = Path(temporal).resolve()
            _materializar(repo, sha_base, sha_head, carpeta, solo_base)
            resultados[clave] = _correr(carpeta)
    return resultados
