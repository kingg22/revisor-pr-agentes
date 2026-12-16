"""Comprueba que lo citado por los agentes exista. Lo que no existe invalida la respuesta."""


def localizar(archivos: dict[str, str], ruta: str, cita: str) -> int | None:
    """Número de línea donde aparece la cita, o None si el archivo o la línea no existen."""
    # Si el modelo cita un bloque, se comprueba su primera línea.
    buscada = next((x.strip() for x in cita.splitlines() if x.strip()), "")
    if ruta not in archivos or not buscada:
        return None
    for numero, linea in enumerate(archivos[ruta].splitlines(), 1):
        if linea.strip() == buscada:
            return numero
    return None
