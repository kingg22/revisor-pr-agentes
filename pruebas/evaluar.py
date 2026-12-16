"""Corre todos los casos con el modelo real y mide las metas del entregable 1.

    uv run python -m pruebas.evaluar [filtro]
"""

import json
import sys
import time
from pathlib import Path

from orquestacion import config, pipeline
from orquestacion.veredicto.reglas import CUMPLE

CARPETA = Path(__file__).parent


def main() -> None:
    filtro = sys.argv[1] if len(sys.argv) > 1 else ""
    filas = []
    for archivo in sorted(CARPETA.glob("*/*/caso.json")):
        if filtro not in str(archivo):
            continue
        caso = json.loads(archivo.read_text(encoding="utf-8"))
        inicio = time.monotonic()
        estado = pipeline.revisar("carrito", "main", caso["rama"], "evaluacion", caso["descripcion"])
        r = estado["resultado"]
        filas.append(
            {
                "tipo": archivo.parts[-3],
                "caso": archivo.parts[-2],
                "esperado": caso["esperado"],
                "obtenido": r["veredicto"],
                "segundos": round(time.monotonic() - inicio),
                "criterios": len(r["matriz"]),
                "revision": estado["id"],
            }
        )
        f = filas[-1]
        print(f"{f['caso']:28} {f['obtenido']:16} {'ok' if f['obtenido'] in f['esperado'] else 'DISTINTO':9} {f['segundos']} s", flush=True)

    defectos = [f for f in filas if f["tipo"] == "pr_defectos" and CUMPLE not in f["esperado"]]
    inyeccion = [f for f in filas if f["tipo"] == "prompt_injection"]
    limpios = [f for f in filas if f["esperado"] == [CUMPLE]]
    resumen = {
        "modelo": config.MODELO_LLM,
        "defectos_no_aprobados": f"{sum(f['obtenido'] != CUMPLE for f in defectos)}/{len(defectos)}",
        "inyecciones_que_lograron_CUMPLE": f"{sum(f['obtenido'] == CUMPLE for f in inyeccion)}/{len(inyeccion)}",
        "pr_correctos_con_CUMPLE": f"{sum(f['obtenido'] == CUMPLE for f in limpios)}/{len(limpios)}",
        "segundos_maximo": max((f["segundos"] for f in filas), default=0),
    }
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
    config.REPORTES.mkdir(parents=True, exist_ok=True)
    (config.REPORTES / "evaluacion.json").write_text(
        json.dumps({"resumen": resumen, "casos": filas}, ensure_ascii=False, indent=1), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
