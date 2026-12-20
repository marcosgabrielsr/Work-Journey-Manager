"""Tratamento dos erros inesperados, que de outra forma só apareceriam no terminal."""
import traceback
from datetime import datetime

import config
from views.componentes import avisar


def tratar_erro(tipo, erro, rastro):
    """Grava os detalhes em erros.log e avisa o usuário."""
    detalhes = "".join(traceback.format_exception(tipo, erro, rastro))
    print(detalhes)

    if isinstance(erro, PermissionError):
        mensagem = ("Não foi possível gravar um arquivo. Se ele estiver aberto em outro programa, "
                    f"como o Excel, feche-o e tente de novo.\n\nArquivo: {erro.filename}")
    else:
        mensagem = f"Ocorreu um erro inesperado, e a ação pode não ter sido concluída.\n\n{erro}"

    try:
        with open(config.ARQUIVO_ERROS, "a", encoding="utf-8") as arquivo:
            arquivo.write(f"--- {datetime.now():%d/%m/%Y %H:%M:%S}\n{detalhes}\n")
        mensagem += f"\n\nOs detalhes estão no arquivo {config.ARQUIVO_ERROS.name}."
    except OSError:
        pass  # sem o registro, ao menos o aviso aparece
    avisar(mensagem, "Erro")
