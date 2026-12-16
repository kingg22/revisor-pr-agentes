"""Revisión por consola: uv run python -m orquestacion.revisar carrito pr/cumple"""

import argparse
import time

from orquestacion import pipeline


def main() -> None:
    p = argparse.ArgumentParser(description="Revisa una rama de PR.")
    p.add_argument("repo", help="ruta del repositorio (relativa a REPOS_PERMITIDOS)")
    p.add_argument("rama_pr")
    p.add_argument("--base", default="main")
    p.add_argument("--autor", default="consola")
    p.add_argument("--descripcion", default="")
    a = p.parse_args()
    inicio = time.monotonic()
    estado = pipeline.revisar(a.repo, a.base, a.rama_pr, a.autor, a.descripcion)
    print((pipeline.carpeta(estado["id"]) / "reporte.md").read_text(encoding="utf-8"))
    print(f"Tiempo: {time.monotonic() - inicio:.0f} s")


if __name__ == "__main__":
    main()
