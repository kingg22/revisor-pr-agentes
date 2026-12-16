"""Aislamiento real del contenedor de pruebas. Se omite si Docker o la imagen no están."""

import subprocess

import pytest

from orquestacion import config
from servidor_mcp.herramientas import pruebas


def _hay_imagen() -> bool:
    try:
        return subprocess.run(["docker", "image", "inspect", config.IMAGEN_SANDBOX], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


pytestmark = pytest.mark.skipif(not _hay_imagen(), reason="falta Docker o la imagen del sandbox")

DESDE_DENTRO = """
import socket
import pytest

def test_sin_red():
    with pytest.raises(OSError):
        socket.create_connection(("1.1.1.1", 53), timeout=3)

def test_sin_escritura_en_el_codigo():
    with pytest.raises(OSError):
        open("/src/nuevo.txt", "w")

def test_sin_escritura_en_el_sistema():
    with pytest.raises(OSError):
        open("/etc/nuevo.txt", "w")
"""


def _correr(tmp_path, codigo):
    tmp_path.chmod(0o755)
    (tmp_path / "test_dentro.py").write_text(codigo)
    (tmp_path / "test_dentro.py").chmod(0o644)
    return pruebas._correr(tmp_path.resolve())


def test_sin_red_ni_escritura(tmp_path):
    resultado = _correr(tmp_path, DESDE_DENTRO)
    assert resultado["ok"], resultado["salida"]
    assert [c["estado"] for c in resultado["casos"]] == ["paso"] * 3


def test_bucle_infinito_se_corta(tmp_path, monkeypatch):
    monkeypatch.setattr(pruebas, "LIMITE_PYTEST", 5)
    resultado = _correr(tmp_path, "def test_bucle():\n    while True:\n        pass\n")
    assert not resultado["ok"]
