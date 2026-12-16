"""Reporte Markdown. Todo texto ajeno se escapa para que no altere el formato."""


def _celda(valor: object) -> str:
    texto = " ".join(str(valor if valor not in (None, "") else "—").split())
    for caracter in ("\\", "`", "|", "<", ">", "[", "]", "*"):
        texto = texto.replace(caracter, "\\" + caracter)
    return texto[:400]


def generar(estado: dict) -> str:
    r = estado["resultado"]
    lineas = [
        f"# Revisión {estado['id']}",
        "",
        f"**Veredicto sugerido: {r['veredicto']}**",
        "",
        f"- Repositorio: {_celda(estado['repo'])}",
        f"- Base: {_celda(estado['rama_base'])} (`{estado['sha_base']}`)",
        f"- PR: {_celda(estado['rama_pr'])} (`{estado['sha_pr']}`)",
        f"- Autor: {_celda(estado['autor'])} · creada: {estado['creada']}",
        "",
        "## Motivos",
        "",
        *([f"- {_celda(m)}" for m in r["motivos"]] or ["- Todos los criterios tienen evidencia y las pruebas pasan."]),
        "",
        "## Matriz de trazabilidad",
        "",
        "| Criterio | Tarea | Archivo:línea | Prueba | Resultado | Estado |",
        "|---|---|---|---|---|---|",
    ]
    for f in r["matriz"]:
        ubicacion = f"{f['archivo']}:{f['linea']}" if f["linea"] else ""
        columnas = (f["criterio"], f["tarea"], ubicacion, f["prueba"], f["resultado"], f["estado"])
        lineas.append("| " + " | ".join(_celda(c) for c in columnas) + " |")
    lineas += ["", "## Hallazgos de estándares", ""]
    lineas += [
        f"- {h['estandar']} en {_celda(h['archivo'])}:{h['linea']} — {_celda(h['analisis'])}" for h in r["hallazgos"]
    ] or ["- Ninguno."]
    lineas += ["", "## Cambios fuera de alcance (informativo)", ""]
    lineas += [f"- {_celda(x)}" for x in r["fuera_de_alcance"]] or ["- Ninguno."]
    lineas += ["", "## Análisis de los agentes (sin verificar)", ""]
    lineas += [f"- {f['criterio']}: {_celda(f['nota'])}" for f in r["matriz"]]
    lineas += ["", "## Decisión humana", ""]
    decision = estado.get("decision")
    if decision:
        lineas.append(
            f"- **{decision['decision']}** por {_celda(decision['usuario'])} el {decision['fecha']} "
            f"sobre `{estado['sha_pr']}`: {_celda(decision['comentario'])}"
        )
    else:
        lineas.append("- Pendiente.")
    return "\n".join(lineas) + "\n"
