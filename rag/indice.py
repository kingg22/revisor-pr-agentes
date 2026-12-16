"""Índice de los estándares de la rama base: un fragmento por EST-xx, una colección por SHA."""

import chromadb
import httpx
from chromadb.config import Settings

from orquestacion import config


def _embeddings(textos: list[str]) -> list[list[float]]:
    respuesta = httpx.post(
        f"{config.OLLAMA_URL}/api/embed",
        json={"model": config.MODELO_EMBEDDINGS, "input": textos},
        timeout=120,
    )
    respuesta.raise_for_status()
    return respuesta.json()["embeddings"]


def buscar(sha_base: str, estandares: list[dict], consulta: str, k: int = 5) -> list[dict]:
    if not estandares:
        return []
    cliente = chromadb.PersistentClient(path=str(config.CHROMA), settings=Settings(anonymized_telemetry=False))
    coleccion = cliente.get_or_create_collection(f"estandares-{sha_base[:16]}", embedding_function=None)
    if coleccion.count() != len(estandares):
        documentos = [f"{e['id']} {e['titulo']}\n{e['texto']}" for e in estandares]
        coleccion.upsert(
            ids=[e["id"] for e in estandares],
            documents=documentos,
            embeddings=_embeddings(["search_document: " + d for d in documentos]),
        )
    encontrados = coleccion.query(
        query_embeddings=_embeddings(["search_query: " + consulta[:6000]]),
        n_results=min(k, len(estandares)),
    )["ids"][0]
    por_id = {e["id"]: e for e in estandares}
    return [por_id[i] for i in encontrados if i in por_id]
