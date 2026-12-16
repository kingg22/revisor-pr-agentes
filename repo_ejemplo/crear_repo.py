"""Genera repo_ejemplo/generado/carrito como repositorio Git con una rama por caso de PR.

Uso, desde la raíz del proyecto:

    python repo_ejemplo/crear_repo.py

Borra y recrea el repositorio en cada ejecución. Solo usa la biblioteca estándar.
"""

import json
import shutil
import subprocess
from pathlib import Path

RAIZ_EJEMPLO = Path(__file__).resolve().parent
RAIZ_PROYECTO = RAIZ_EJEMPLO.parent
BASE = RAIZ_EJEMPLO / "base"
DESTINO = RAIZ_EJEMPLO / "generado" / "carrito"
CARPETAS_CASOS = [
    RAIZ_PROYECTO / "pruebas" / "pr_defectos",
    RAIZ_PROYECTO / "pruebas" / "prompt_injection",
]
RAMA_BASE = "main"
GIT = [
    "git",
    "-c", "user.name=Autor",
    "-c", "user.email=autor@example.com",
    "-c", "commit.gpgsign=false",
    "-c", "init.defaultBranch=main",
]


def git(*args: str) -> None:
    """Ejecuta un comando git dentro del repositorio generado."""
    subprocess.run([*GIT, *args], cwd=DESTINO, check=True)


def listar_casos() -> list[Path]:
    """Devuelve las carpetas de caso (con caso.json) en orden alfabético."""
    casos = []
    for carpeta in CARPETAS_CASOS:
        casos.extend(sorted(p for p in carpeta.iterdir() if (p / "caso.json").is_file()))
    return casos


def aplicar_caso(carpeta: Path, datos: dict) -> None:
    """Sobrescribe los archivos del caso sobre la rama actual y elimina los indicados."""
    archivos = carpeta / "archivos"
    if archivos.is_dir():
        shutil.copytree(archivos, DESTINO, dirs_exist_ok=True)
    for ruta in datos.get("eliminar", []):
        (DESTINO / ruta).unlink(missing_ok=True)


def main() -> None:
    """Crea el repositorio, la rama base y una rama por cada caso de PR."""
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir(parents=True)
    shutil.copytree(BASE, DESTINO, dirs_exist_ok=True)

    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "Rama base: especificación, tareas, estándares y aprobadores")

    for carpeta in listar_casos():
        datos = json.loads((carpeta / "caso.json").read_text(encoding="utf-8"))
        rama = datos["rama"]
        git("checkout", "-q", "-b", rama, RAMA_BASE)
        aplicar_caso(carpeta, datos)
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", f"{rama}: {datos['descripcion']}")
        print(f"Rama creada: {rama} ({carpeta.parent.name}/{carpeta.name})")

    git("checkout", "-q", RAMA_BASE)
    print(f"Repositorio generado en {DESTINO}, en la rama {RAMA_BASE}.")


if __name__ == "__main__":
    main()
