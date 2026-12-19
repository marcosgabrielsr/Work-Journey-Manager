# Documentação do Sistema de Pontos

Sistema de mesa (Python + tkinter) para os colaboradores da loja registrarem o ponto e para
o administrador gerar as planilhas mensais em Excel.

| Documento | Conteúdo |
|---|---|
| [funcionalidades.md](funcionalidades.md) | O que cada tela faz e quais regras aplica |
| [dados.md](dados.md) | Bancos de dados, senha e planilhas |
| [arquitetura.md](arquitetura.md) | Organização do código em MVC |
| [problemas-conhecidos.md](problemas-conhecidos.md) | O que está errado, incompleto ou arriscado |

Ao mudar um comportamento do sistema, atualize o documento correspondente. Ao corrigir um
problema, retire-o de `problemas-conhecidos.md`.

## Como executar

Requisitos: Python 3, `tkinter` e `openpyxl`.

```
pip install -r requirements.txt
python main.py
```

No Windows, o `tkinter` já vem com o instalador do Python. No Ubuntu/Pop!_OS, instale com
`sudo apt install python3-tk`.

Na primeira execução os bancos são criados vazios. Para começar:

1. Em **Gerenciamento > Alterar Senha de Administrador**, cadastre a senha de administrador.
2. Em **Gerenciamento > Gerenciar Colaboradores**, cadastre os colaboradores.
