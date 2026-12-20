"""Acesso ao SQLite compartilhado pelos models."""
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

import config


@contextmanager
def conectar(caminho):
    """Abre uma conexão, confirma as alterações se tudo der certo e sempre fecha."""
    conn = sqlite3.connect(caminho)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def fazer_backup(caminho, pasta=config.PASTA_BACKUPS):
    """Copia o banco para a pasta de backups e retorna o caminho da cópia."""
    pasta = Path(pasta)
    pasta.mkdir(exist_ok=True)
    agora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    destino = pasta / f"{Path(caminho).stem}_{agora}.bd"
    with closing(sqlite3.connect(caminho)) as origem, closing(sqlite3.connect(destino)) as copia:
        origem.backup(copia)
    return destino
