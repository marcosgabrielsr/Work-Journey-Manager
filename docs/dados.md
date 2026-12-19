# Dados

Todos os arquivos ficam na raiz do projeto. Os caminhos são definidos em `config.py`.

| Arquivo | Conteúdo | No git? |
|---|---|---|
| `colab.bd` | Colaboradores (SQLite) | Não |
| `pontos.bd` | Pontos (SQLite) | Não |
| `senha.json` | Senha de administrador | Não |
| `planilhas/MM-AAAA/COD-MM-AAAA.xlsx` | Planilhas geradas (COD é o código do colaborador) | Não |
| `controle_de_ponto.xlsx` | Modelo das planilhas | Sim |

O que não está no git não tem nenhuma cópia automática. Faça backup desses arquivos.

## colab.bd, tabela `colab`

| Coluna | Tipo | Observação |
|---|---|---|
| `cod` | INTEGER | Chave primária |
| `nome_colab` | CHAR(40) | Não é único (P4) |
| `senha` | CHAR(40) | Texto puro (P10) |

## pontos.bd, tabela `pontos`

| Coluna | Tipo | Observação |
|---|---|---|
| `cod` | INTEGER | Chave primária |
| `nome_pontos` | CHAR(40) | Nome do colaborador, e não o código (P4) |
| `horario` | CHAR(8) | `HHMM`, sem dois-pontos |
| `data` | CHAR(10) | `DD/MM/AAAA` |
| `tipo` | INTEGER | 0 início, 1 saída para almoço, 2 retorno do almoço, 3 fim |
| `origem` | INTEGER | 0 automático, 1 manual, 2 administrador, NULL desconhecida |
| `registrado_em` | CHAR(16) | `DD/MM/AAAA HH:MM`, NULL em pontos antigos |

`origem` e `registrado_em` são acrescentadas automaticamente, sem perda de dados, quando o sistema
abre um banco antigo. Se houver pontos repetidos para o mesmo dia e momento, a planilha usa o
primeiro que foi gravado.

## senha.json

```json
{"senha": "..."}
```

Arquivos antigos também têm o campo `confirn`, que não é mais usado.

## controle_de_ponto.xlsx

| Local | Uso |
|---|---|
| 1ª aba, `C4` | Primeiro dia do mês, preenchido pelo sistema |
| 2ª aba, `D4` | Nome do colaborador, preenchido pelo sistema |
| 2ª aba, `D7:G37` | Horários; o dia 1 fica na linha 7 |
| 2ª aba, `T6:V13` | Carga horária por dia da semana |

As demais colunas são fórmulas do modelo. O código depende da ordem das abas e dessas posições.
