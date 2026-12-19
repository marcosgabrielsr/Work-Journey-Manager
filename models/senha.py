"""Model da senha de administrador (senha.json)."""
import json
from pathlib import Path

import config


class SenhaModel:
    def __init__(self, caminho=config.ARQUIVO_SENHA):
        self.caminho = Path(caminho)

    def existe(self):
        return self._ler() is not None

    def verificar(self, senha):
        return self.existe() and senha == self._ler()

    def definir(self, nova_senha):
        with open(self.caminho, "w") as arquivo:
            json.dump({"senha": nova_senha}, arquivo, indent=2)

    def _ler(self):
        if not self.caminho.exists():
            return None
        with open(self.caminho) as arquivo:
            return json.load(arquivo)["senha"]
