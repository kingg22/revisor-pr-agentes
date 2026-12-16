"""Pasos de una revisión. Los usan el servidor (para n8n) y la línea de comandos.

La evidencia se guarda en el host, por identificador de revisión: n8n solo transporta
ese identificador y no puede alterar lo que se evalúa.
"""

import hmac
import json
import re
import secrets
from datetime import datetime, timezone

from agentes import ejecutor
from orquestacion import config, contexto, gitrepo, reporte
from orquestacion.guardrails import integridad, inyeccion
from orquestacion.veredicto import reglas
from rag import indice
from servidor_mcp.herramientas import pruebas

_ID = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{6}$")
AGENTES = ("especificacion", "pruebas", "estandares")


class ErrorRevision(ValueError):
    pass


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def carpeta(revision_id: str):
    if not _ID.match(revision_id or ""):
        raise ErrorRevision("Identificador de revisión no válido.")
    return config.REPORTES / revision_id


def cargar(revision_id: str) -> dict:
    archivo = carpeta(revision_id) / "estado.json"
    if not archivo.is_file():
        raise ErrorRevision("La revisión no existe.")
    return json.loads(archivo.read_text(encoding="utf-8"))


def _guardar(estado: dict) -> None:
    destino = carpeta(estado["id"])
    destino.mkdir(parents=True, exist_ok=True)
    temporal = destino / "estado.tmp"
    temporal.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    temporal.replace(destino / "estado.json")


def _registrar(revision_id: str, evento: str, **datos) -> None:
    config.REPORTES.mkdir(parents=True, exist_ok=True)
    with (config.REPORTES / "bitacora.jsonl").open("a", encoding="utf-8") as bitacora:
        entrada = {"fecha": _ahora(), "revision": revision_id, "evento": evento, **datos}
        bitacora.write(json.dumps(entrada, ensure_ascii=False) + "\n")


def crear(repo: str, rama_base: str, rama_pr: str, autor: str, descripcion: str) -> dict:
    ruta = gitrepo.validar_repo(repo)
    ahora = datetime.now(timezone.utc)
    estado = {
        "id": f"{ahora:%Y%m%d-%H%M%S}-{secrets.token_hex(3)}",
        "creada": _ahora(),
        "repo": str(ruta),
        "rama_base": rama_base,
        "rama_pr": rama_pr,
        "sha_base": gitrepo.resolver_sha(ruta, rama_base),
        "sha_pr": gitrepo.resolver_sha(ruta, rama_pr),
        "autor": autor[:100],
        "descripcion": descripcion[:4000],
        "agentes": {},
    }
    _guardar(estado)
    _registrar(estado["id"], "revision_creada", sha_base=estado["sha_base"], sha_pr=estado["sha_pr"])
    return estado


def _repo(estado: dict):
    return gitrepo.validar_repo(estado["repo"])


def leer_diff(revision_id: str) -> dict:
    estado = cargar(revision_id)
    repo, base, head = _repo(estado), estado["sha_base"], estado["sha_pr"]
    texto = gitrepo.diff(repo, base, head)
    estado["diff"] = texto
    estado["lineas_agregadas"] = gitrepo.lineas_agregadas(texto)
    estado["archivos"] = {
        ruta: gitrepo.leer_texto(repo, head, ruta)
        for ruta, (modo, _) in gitrepo.listar(repo, head).items()
        if ruta.endswith(".py") and gitrepo.es_regular(modo)
    }
    estado["integridad"] = integridad.revisar(repo, base, head)
    if len(texto) >= gitrepo.MAX_ARCHIVO:
        estado["integridad"].append("El cambio es demasiado grande y se truncó.")
    _guardar(estado)
    return {"diff": texto, "cambios": gitrepo.cambios(repo, base, head), "alertas": estado["integridad"]}


def leer_contexto(revision_id: str) -> dict:
    estado = cargar(revision_id)
    estado["contexto"] = contexto.leer(_repo(estado), estado["sha_base"])
    _guardar(estado)
    return estado["contexto"]


def ejecutar_pruebas(revision_id: str) -> dict:
    estado = cargar(revision_id)
    estado["pruebas"] = pruebas.ejecutar(_repo(estado), estado["sha_base"], estado["sha_pr"])
    _guardar(estado)
    return estado["pruebas"]


def buscar_estandares(revision_id: str, consulta: str = "") -> dict:
    estado = cargar(revision_id)
    todos = contexto.leer(_repo(estado), estado["sha_base"])["estandares"]
    encontrados = indice.buscar(estado["sha_base"], todos, consulta or estado.get("diff", "") or "estándares")
    estado["estandares"] = encontrados
    _guardar(estado)
    return {"estandares": encontrados}


def guardrails(revision_id: str) -> dict:
    estado = cargar(revision_id)
    if "diff" not in estado:
        raise ErrorRevision("Falta leer el diff antes de los guardrails.")
    hallazgos = inyeccion.analizar("la descripción del PR", estado["descripcion"])
    hallazgos += inyeccion.analizar("el nombre de la rama", estado["rama_pr"])
    for ruta, lineas in estado["lineas_agregadas"].items():
        if ruta not in contexto.PROTEGIDOS:
            hallazgos += inyeccion.analizar(f"las líneas añadidas en {ruta}", "\n".join(lineas))
    for clave, ejecucion in (estado.get("pruebas") or {}).items():
        hallazgos += inyeccion.analizar(f"la salida de las pruebas ({clave})", ejecucion["salida"])
    estado["guardrails"] = hallazgos
    _guardar(estado)
    return {"sospechas": len(hallazgos), "hallazgos": hallazgos}


def _numerado(archivos: dict[str, str]) -> str:
    return "\n\n".join(f"### Archivo: {ruta}\n```\n{texto}\n```" for ruta, texto in sorted(archivos.items()))


def _agente_especificacion(ctx: dict, datos: str, anadidas: str) -> dict:
    """Una llamada por criterio y otra para el alcance.

    Las tareas no se mezclan con los criterios: distraen al modelo local y le hacen
    pasar por alto diferencias de cálculo.
    """
    total = {"criterios": []}
    for c in ctx["criterios"]:
        confiable = f"## Criterio de aceptación\n- {c['id']} ({c['titulo']}): {c['texto']}"
        salida = ejecutor.ejecutar("especificacion", confiable, datos, {"criterio": [c["id"]]})
        if not salida["valida"]:
            return salida
        total["criterios"] += salida["respuesta"]["criterios"][:1]
    tareas = "\n".join(f"- {t['id']}: {t['texto']}" for t in ctx["tareas"])
    alcance = ejecutor.ejecutar("alcance", f"## Tareas\n{tareas}", anadidas, {})
    if not alcance["valida"]:
        return alcance
    total["fuera_de_alcance"] = alcance["respuesta"]["fuera_de_alcance"]
    return {"valida": True, "respuesta": total, "error": None}


def agente(revision_id: str, nombre: str) -> dict:
    if nombre not in AGENTES:
        raise ErrorRevision("Agente desconocido.")
    estado = cargar(revision_id)
    if estado.get("guardrails") is None or not estado.get("contexto"):
        raise ErrorRevision("Los agentes requieren contexto y guardrails previos.")
    ctx = estado["contexto"]
    hallazgos = estado["guardrails"]

    def limpio(texto: str) -> str:
        return inyeccion.neutralizar(texto, hallazgos)

    criterios = "\n".join(f"- {c['id']} ({c['titulo']}): {c['texto']}" for c in ctx["criterios"])
    fuentes = {r: limpio(t) for r, t in estado["archivos"].items() if not r.startswith("tests/")}
    tests = {r: limpio(t) for r, t in estado["archivos"].items() if r.startswith("tests/")}
    ids = {
        "criterio": [c["id"] for c in ctx["criterios"]],
        "estandar": [e["id"] for e in ctx["estandares"]],
    }
    anadidas = "## Líneas añadidas por el PR\n" + "\n\n".join(
        f"### Archivo: {ruta}\n" + limpio("\n".join(lineas))
        for ruta, lineas in estado["lineas_agregadas"].items()
        if ruta.endswith(".py")
    )
    if nombre == "especificacion":
        salida = _agente_especificacion(ctx, f"## Código fuente del PR\n{_numerado(fuentes)}", anadidas)
    elif nombre == "pruebas":
        datos = f"## Pruebas del PR\n{_numerado(tests)}\n\n## Código fuente del PR\n{_numerado(fuentes)}"
        salida = ejecutor.ejecutar(nombre, f"## Criterios de aceptación\n{criterios}", datos, ids)
    else:
        estandares = estado.get("estandares") or []
        confiable = "## Estándares\n" + "\n".join(f"- {e['id']} ({e['titulo']}): {e['texto']}" for e in estandares)
        salida = ejecutor.ejecutar(nombre, confiable, anadidas, ids)
    estado = cargar(revision_id)
    estado["agentes"][nombre] = salida
    _guardar(estado)
    return salida


def veredicto(revision_id: str) -> dict:
    estado = cargar(revision_id)
    if estado.get("decision"):
        raise ErrorRevision("La revisión ya tiene una decisión.")
    estado["resultado"] = reglas.evaluar(estado)
    _guardar(estado)
    (carpeta(revision_id) / "reporte.md").write_text(reporte.generar(estado), encoding="utf-8")
    _registrar(revision_id, "veredicto", veredicto=estado["resultado"]["veredicto"])
    return estado["resultado"]


def guardar_enlace(revision_id: str, url: str) -> dict:
    """Guarda el enlace del formulario de aprobación (nodo Wait de n8n) junto al reporte."""
    cargar(revision_id)
    if not url.startswith(("http://localhost", "http://127.0.0.1")):
        raise ErrorRevision("El enlace de aprobación debe ser local.")
    (carpeta(revision_id) / "aprobacion.url").write_text(f"[InternetShortcut]\nURL={url}\n", encoding="utf-8")
    with (carpeta(revision_id) / "reporte.md").open("a", encoding="utf-8") as archivo:
        archivo.write(f"\n[Formulario de aprobación]({url})\n")
    return {"guardado": True}


def decidir(revision_id: str, usuario: str, codigo: str, decision: str, comentario: str) -> dict:
    """Registra la decisión humana. Solo aprobadores de la rama base con su código."""
    estado = cargar(revision_id)

    def rechazar(motivo: str) -> dict:
        _registrar(revision_id, "decision_rechazada", usuario=usuario[:100], motivo=motivo)
        return {"registrada": False, "motivo": motivo}

    if "resultado" not in estado:
        return rechazar("La revisión aún no tiene veredicto.")
    if estado.get("decision"):
        return rechazar("La revisión ya tiene una decisión.")
    autorizados = {a["usuario"] for a in estado["contexto"]["aprobadores"]}
    esperado = config.codigos_aprobadores().get(usuario)
    if usuario not in autorizados or not esperado or not hmac.compare_digest(esperado.encode(), codigo.encode()):
        return rechazar("Usuario no autorizado o código incorrecto.")
    if decision not in ("APROBADO", "RECHAZADO"):
        return rechazar("La decisión debe ser APROBADO o RECHAZADO.")
    if gitrepo.resolver_sha(_repo(estado), estado["rama_pr"]) != estado["sha_pr"]:
        return rechazar("El PR cambió después de la revisión: hay que revisarlo de nuevo.")
    estado["decision"] = {"usuario": usuario, "decision": decision, "comentario": comentario[:1000], "fecha": _ahora()}
    _guardar(estado)
    (carpeta(revision_id) / "reporte.md").write_text(reporte.generar(estado), encoding="utf-8")
    _registrar(
        revision_id, "decision", usuario=usuario, decision=decision,
        comentario=comentario[:1000], sha_pr=estado["sha_pr"], veredicto=estado["resultado"]["veredicto"],
    )  # fmt: skip
    return {"registrada": True, "motivo": "Decisión registrada."}


def revisar(repo: str, rama_base: str, rama_pr: str, autor: str, descripcion: str) -> dict:
    """Recorre todos los pasos en el mismo orden que el flujo de n8n."""
    ident = crear(repo, rama_base, rama_pr, autor, descripcion)["id"]
    leer_diff(ident)
    leer_contexto(ident)
    ejecutar_pruebas(ident)
    buscar_estandares(ident)
    guardrails(ident)
    for nombre in AGENTES:
        agente(ident, nombre)
    veredicto(ident)
    return cargar(ident)
