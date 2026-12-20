"""Caminhos e constantes usados por todo o sistema."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Arquivos de dados (continuam na raiz do projeto)
BD_COLABORADORES = BASE_DIR / "colab.bd"
BD_PONTOS = BASE_DIR / "pontos.bd"
ARQUIVO_SENHA = BASE_DIR / "senha.json"
MODELO_PLANILHA = BASE_DIR / "controle_de_ponto.xlsx"
PASTA_PLANILHAS = BASE_DIR / "planilhas"
PASTA_BACKUPS = BASE_DIR / "backups"
ARQUIVO_ERROS = BASE_DIR / "erros.log"

ICONE_USUARIO = BASE_DIR / "assets" / "user_icon.png"
