"""Genera .env (token del servidor y códigos de los aprobadores) y la credencial de n8n."""

import json
import secrets

from orquestacion import config


def main() -> None:
    archivo = config.RAIZ / ".env"
    if not archivo.exists():
        codigos = ",".join(f"{u}:{secrets.token_hex(4)}" for u in ("ana", "luis"))
        archivo.write_text(
            f"REVISOR_TOKEN={secrets.token_hex(24)}\nAPROBADOR_CODIGOS={codigos}\n", encoding="utf-8"
        )
        archivo.chmod(0o600)
        print("Creado .env: ahí están los códigos de los aprobadores de prueba.")
    valores = dict(x.split("=", 1) for x in archivo.read_text().splitlines() if "=" in x)
    credencial = [
        {
            "id": "revisorToken0001",
            "name": "Token del revisor",
            "type": "httpBearerAuth",
            "data": {"token": valores["REVISOR_TOKEN"]},
        }
    ]
    destino = config.RAIZ / ".n8n"
    destino.mkdir(exist_ok=True)
    (destino / "credenciales.json").write_text(json.dumps(credencial), encoding="utf-8")


if __name__ == "__main__":
    main()
