"""Acesso ao SQLite compartilhado pelos models."""
import sqlite3
from contextlib import contextmanager


@contextmanager
def conectar(caminho):
    """Abre uma conexão, confirma as alterações se tudo der certo e sempre fecha."""
    conn = sqlite3.connect(caminho)
    try:
        with conn:
            yield conn
    finally:
        conn.close()
