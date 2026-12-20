"""Model da senha de administrador (senha.json)."""
import json
from pathlib import Path

import config
from models.criptografia import conferir, esta_protegida, proteger


class SenhaModel:
    def __init__(self, caminho=config.ARQUIVO_SENHA):
        self.caminho = Path(caminho)
        self._proteger_senha_antiga()

    def _proteger_senha_antiga(self):
        """Converte a senha que versões antigas gravavam em texto puro."""
        senha = self._ler()
        if senha and not esta_protegida(senha):
            self.definir(senha)

    def existe(self):
        return bool(self._ler())

    def verificar(self, senha):
        return senha is not None and self.existe() and conferir(senha, self._ler())

    def definir(self, nova_senha):
        with open(self.caminho, "w") as arquivo:
            json.dump({"senha": proteger(nova_senha)}, arquivo, indent=2)

    def _ler(self):
        if not self.caminho.exists():
            return None
        with open(self.caminho) as arquivo:
            return json.load(arquivo)["senha"]
