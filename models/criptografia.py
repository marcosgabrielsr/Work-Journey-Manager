"""Proteção das senhas. Guarda só um hash, do qual não dá para obter a senha original.

Formato: pbkdf2_sha256$iterações$sal$hash
"""
import hashlib
import hmac
import os

PREFIXO = "pbkdf2_sha256$"
ITERACOES = 600_000


def _calcular(senha, sal, iteracoes):
    return hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, iteracoes)


def proteger(senha):
    sal = os.urandom(16)
    return f"{PREFIXO}{ITERACOES}${sal.hex()}${_calcular(senha, sal, ITERACOES).hex()}"


def esta_protegida(texto):
    return texto.startswith(PREFIXO)


def conferir(senha, protegida):
    """Indica se a senha corresponde ao hash gravado."""
    if not esta_protegida(protegida):
        return False
    _, iteracoes, sal, esperado = protegida.split("$")
    calculado = _calcular(senha, bytes.fromhex(sal), int(iteracoes))
    return hmac.compare_digest(calculado, bytes.fromhex(esperado))
