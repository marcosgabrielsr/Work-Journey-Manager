# Arquitetura

O projeto segue o padrão MVC.

```
main.py                        inicia o sistema
config.py                      caminhos dos arquivos
models/                        dados e regras de armazenamento
  banco.py                     conexão com o SQLite
  criptografia.py              hash das senhas
  colaborador.py               colab.bd
  ponto.py                     pontos.bd
  ocorrencia.py                faltas e atestados (pontos.bd)
  feriado.py                   feriados e cálculo dos nacionais (pontos.bd)
  senha.py                     senha.json
  planilha.py                  arquivos .xlsx
views/                         janelas
  componentes.py               cores, janela modal, campos com máscara, avisos
  main_view.py                 tela principal
  colaboradores_view.py        gerenciar colaboradores
  pontos_view.py               gerenciar dados
  feriados_view.py             gerenciar feriados
  planilha_view.py             gerar planilha
  previa_view.py               pré-visualizar e editar os horários do mês
  faltas_view.py               atestado, adicionar e remover faltas
  senha_view.py                pedir, cadastrar e alterar senha
controllers/                   um por janela ou assunto
  erros.py                     aviso e registro de erros inesperados
  validacao.py                 validações compartilhadas
assets/                        ícone
```

## Regras das camadas

- **Models** não importam `tkinter`, views nem controllers.
- **Views** não acessam bancos nem arquivos de dados. Mostram o que recebem, devolvem o que foi
  digitado e chamam o controller nos cliques.
- **Controllers** leem a view, validam, chamam o model e mostram o resultado.

`MainController` cria os models uma única vez e os repassa aos outros controllers.

## Exemplo: registrar um ponto

1. `MainView` chama `MainController.registrar_ponto`.
2. O controller lê os campos com `view.obter_dados()`.
3. Consulta `PontoModel.registrados_hoje` e valida turno, horário e senha.
4. Grava com `PontoModel.registrar_hoje`, que define a origem e a hora do registro.
5. Avisa o usuário e limpa a tela.

## Onde mexer

| Para | Altere |
|---|---|
| Mudar uma regra de registro do ponto | `controllers/main_controller.py` |
| Acrescentar uma coluna ao banco de pontos | `models/ponto.py`, incluindo a atualização de bancos antigos em `_criar_tabela` |
| Mudar cores ou componentes comuns | `views/componentes.py` |
| Mudar o preenchimento da planilha ou o que conta como falta | `models/planilha.py` |
| Mudar a lista de feriados nacionais | `models/feriado.py` |

O projeto ainda não tem testes automatizados.
