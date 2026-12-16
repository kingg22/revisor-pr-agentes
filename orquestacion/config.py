"""Configuración leída del entorno y de .env."""

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _cargar_env() -> None:
    archivo = RAIZ / ".env"
    if not archivo.exists():
        return
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            os.environ.setdefault(clave.strip(), valor.strip())


_cargar_env()

REPORTES = RAIZ / "datos" / "reportes"
CHROMA = RAIZ / "datos" / "chroma"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODELO_LLM = os.environ.get("MODELO_LLM", "qwen2.5-coder:7b")
MODELO_EMBEDDINGS = os.environ.get("MODELO_EMBEDDINGS", "nomic-embed-text")
IMAGEN_SANDBOX = os.environ.get("IMAGEN_SANDBOX", "revisor-sandbox:1")
PUERTO = int(os.environ.get("REVISOR_PUERTO", "8765"))


def repos_permitidos() -> list[Path]:
    """Solo se revisan repositorios dentro de estas carpetas."""
    valor = os.environ.get("REPOS_PERMITIDOS", str(RAIZ / "repo_ejemplo" / "generado"))
    return [Path(p).expanduser().resolve() for p in valor.split(os.pathsep) if p]


def token_api() -> str:
    return os.environ.get("REVISOR_TOKEN", "")


def codigos_aprobadores() -> dict[str, str]:
    pares = os.environ.get("APROBADOR_CODIGOS", "")
    return dict(p.split(":", 1) for p in pares.split(",") if ":" in p)
