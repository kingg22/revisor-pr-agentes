"""Punto de entrada del contenedor: corre pytest y emite un único resultado marcado.

La marca llega por stdin para que el código del PR no pueda conocerla ni
imitar la línea de resultado.
"""

import json
import subprocess
import sys
from pathlib import Path

marca = sys.stdin.readline().strip()
limite = int(sys.argv[1])
with open("/tmp/salida.txt", "wb") as salida:
    try:
        codigo = subprocess.run(
            ["/usr/local/bin/pytest", "-p", "no:cacheprovider", "--junitxml=/tmp/r.xml", "-q", "-rP"],
            cwd="/src",
            stdin=subprocess.DEVNULL,
            stdout=salida,
            stderr=subprocess.STDOUT,
            timeout=limite,
        ).returncode
    except subprocess.TimeoutExpired:
        codigo = -1

junit = Path("/tmp/r.xml")
resultado = {
    "codigo": codigo,
    "salida": Path("/tmp/salida.txt").read_bytes()[-20000:].decode(errors="replace"),
    "junit": junit.read_text(errors="replace")[:500000] if junit.is_file() else "",
}
print(f"\n{marca}{json.dumps(resultado)}", flush=True)
