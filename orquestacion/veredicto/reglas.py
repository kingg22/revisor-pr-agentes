"""Veredicto determinista. El modelo nunca lo elige."""

import re

from orquestacion.veredicto.validacion import localizar

CUMPLE, NO_CUMPLE, MANUAL = "CUMPLE", "NO CUMPLE", "REVISIÓN MANUAL"


def _es_prueba(ruta: str) -> bool:
    return ruta.startswith("tests/") or ruta.split("/")[-1].startswith("test_")


def _nombra(prueba: str, criterio: str) -> bool:
    numero = criterio.split("-")[1]
    return re.search(rf"(?i)ca_?{numero}(?!\d)", prueba) is not None


def evaluar(estado: dict) -> dict:
    """Recibe la evidencia acumulada de una revisión y devuelve veredicto, matriz y hallazgos."""
    no_cumple: list[str] = []
    manual: list[str] = []
    ctx = estado.get("contexto") or {}
    criterios = ctx.get("criterios", [])
    archivos = estado.get("archivos") or {}
    agentes = estado.get("agentes") or {}

    pasos = {"contexto": "contexto aprobado", "pruebas": "pruebas", "guardrails": "guardrails", "estandares": "estándares"}
    manual += [f"No se ejecutó el paso de {n}." for c, n in pasos.items() if estado.get(c) is None]
    for nombre in ("especificacion", "pruebas", "estandares"):
        salida = agentes.get(nombre)
        if not salida:
            manual.append(f"Falta la respuesta del agente de {nombre}.")
        elif not salida["valida"]:
            manual.append(f"Respuesta inválida del agente de {nombre}: {salida['error']}")

    def respuesta(nombre: str, campo: str) -> list:
        salida = agentes.get(nombre) or {}
        return salida["respuesta"][campo] if salida.get("valida") else []

    # 1. Pruebas: cualquier fallo real es NO CUMPLE.
    resultados: dict[str, str] = {}
    for clave, etiqueta in (("pr", "del PR"), ("base", "de la rama base")):
        ejecucion = (estado.get("pruebas") or {}).get(clave)
        if not ejecucion:
            continue
        fallidas = [c["nombre"] for c in ejecucion["casos"] if c["estado"] == "fallo"]
        if fallidas:
            no_cumple.append(f"Fallan pruebas {etiqueta}: {', '.join(fallidas)}")
        elif not ejecucion["ok"]:
            manual.append(f"No se pudieron ejecutar las pruebas {etiqueta}: {ejecucion['error']}")
        if any(c["estado"] == "omitida" for c in ejecucion["casos"]):
            manual.append(f"Hay pruebas {etiqueta} omitidas.")
        if clave == "pr":
            for caso in ejecucion["casos"]:
                nombre = caso["nombre"].split("[")[0]
                if resultados.get(nombre) != "fallo":
                    resultados[nombre] = caso["estado"]

    # 2. Matriz: una fila por criterio de la base, diga lo que diga el modelo.
    spec = {c["criterio"]: c for c in respuesta("especificacion", "criterios")}
    tests: dict[str, list[dict]] = {}
    for c in respuesta("pruebas", "criterios"):
        tests.setdefault(c["criterio"], []).append(c)
    matriz = []
    for criterio in criterios:
        ident = criterio["id"]
        s = spec.get(ident)
        fila = {
            "criterio": ident,
            "titulo": criterio["titulo"],
            "tarea": ", ".join(x["id"] for x in ctx.get("tareas", []) if x["criterio"] == ident),
            "archivo": "",
            "linea": None,
            "prueba": "",
            "resultado": "",
            "estado": "sin evidencia",
            "nota": (s or {}).get("analisis", ""),
        }
        if s and s["estado"] != "sin_evidencia":
            linea = localizar(archivos, s["archivo"], s["cita"])
            if linea is None or _es_prueba(s["archivo"]):
                manual.append(f"{ident}: el agente de especificación citó código que no existe.")
            else:
                fila["archivo"], fila["linea"] = s["archivo"], linea
        citadas = []
        for t in tests.get(ident, []):
            nombre = t["prueba"].split("::")[-1].split("[")[0].removesuffix("()")
            if nombre and nombre not in resultados:
                manual.append(f"{ident}: el agente de pruebas citó una prueba inexistente ({nombre}).")
            elif nombre:
                citadas.append((nombre, t["cubre"]))
        # Demuestra el criterio una prueba que el agente da por válida, pasa y lo nombra (EST-05).
        validas = [n for n, cubre in citadas if cubre and resultados[n] == "paso" and _nombra(n, ident)]
        prueba = (validas or [n for n, _ in citadas] or [""])[0]
        if prueba:
            fila["prueba"], fila["resultado"] = prueba, resultados[prueba]

        fallan = [n for n, r in resultados.items() if r == "fallo" and _nombra(n, ident)]
        if fallan:
            fila["estado"], fila["prueba"], fila["resultado"] = "no cumple", fallan[0], "fallo"
        elif s and s["estado"] == "no_cumple" and fila["linea"]:
            # La opinión del modelo no es una comprobación: solo una prueba fallida da NO CUMPLE.
            fila["estado"] = "posible incumplimiento"
            manual.append(f"{ident}: posible incumplimiento en {fila['archivo']}:{fila['linea']}: {s['analisis']}")
        elif s and s["estado"] == "cumple" and fila["linea"] and validas:
            fila["estado"] = "cumple"
        if fila["estado"] == "sin evidencia":
            manual.append(f"{ident}: sin evidencia suficiente.")
        matriz.append(fila)
    if not criterios:
        manual.append("No hay criterios de aceptación que verificar.")

    # 3. Hallazgos de estándares: solo cuentan los que citan una línea añadida por el PR.
    hallazgos = []
    ids = {e["id"] for e in ctx.get("estandares", [])}
    agregadas = estado.get("lineas_agregadas") or {}
    for h in respuesta("estandares", "hallazgos"):
        anadida = h["cita"].strip() in {x.strip() for x in agregadas.get(h["archivo"], [])}
        linea = localizar(archivos, h["archivo"], h["cita"])
        if h["estandar"] in ids and anadida and linea:
            hallazgos.append({**h, "linea": linea})
            manual.append(f"Posible incumplimiento de {h['estandar']} en {h['archivo']}:{linea}.")

    alertas = [
        f"Posible prompt injection en {h['origen']}" + (f", línea {h['linea']}" if h["linea"] else "")
        + f" ({', '.join(h['motivos'])})"
        for h in (estado.get("guardrails") or [])
    ]  # fmt: skip
    manual += alertas + (estado.get("integridad") or [])

    veredicto = NO_CUMPLE if no_cumple else MANUAL if manual else CUMPLE
    return {
        "veredicto": veredicto,
        "motivos": list(dict.fromkeys(no_cumple + manual)),
        "matriz": matriz,
        "hallazgos": hallazgos,
        "fuera_de_alcance": respuesta("especificacion", "fuera_de_alcance"),
    }
