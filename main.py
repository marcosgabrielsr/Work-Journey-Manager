"""Ponto de entrada do Sistema de Pontos. Execute com: python main.py"""
import sys

from controllers.erros import tratar_erro
from controllers.main_controller import MainController

if __name__ == "__main__":
    try:
        MainController().iniciar()
    except Exception:
        # Erros ao abrir o sistema, como um banco de dados danificado
        tratar_erro(*sys.exc_info())
        sys.exit(1)
