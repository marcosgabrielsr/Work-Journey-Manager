# Dados

Todos os arquivos ficam na raiz do projeto. Os caminhos são definidos em `config.py`.

| Arquivo | Conteúdo | No git? |
|---|---|---|
| `colab.bd` | Colaboradores (SQLite) | Não |
| `pontos.bd` | Pontos, faltas, atestados e feriados (SQLite) | Não |
| `senha.json` | Senha de administrador | Não |
| `planilhas/MM-AAAA/COD-MM-AAAA.xlsx` | Planilhas geradas (COD é o código do colaborador) | Não |
| `backups/pontos_DATA_HORA.bd` | Cópias feitas antes de remover dados antigos | Não |
| `erros.log` | Detalhes dos erros inesperados | Não |
| `controle_de_ponto.xlsx` | Modelo das planilhas | Sim |

O que não está no git não tem nenhuma cópia automática. Faça backup desses arquivos.

## colab.bd, tabela `colab`

| Coluna | Tipo | Observação |
|---|---|---|
| `cod` | INTEGER | Chave primária |
| `nome_colab` | CHAR(40) | Não é único (P4) |
| `senha` | CHAR(40) | Hash (veja [Senhas](#senhas)); vazio se não houver senha |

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

## pontos.bd, tabela `ocorrencias`

Guarda só o que o administrador lançou. A falta de quem não registrou pontos é calculada, não
gravada. Há no máximo uma ocorrência por colaborador e dia.

| Coluna | Tipo | Observação |
|---|---|---|
| `cod_colab` | INTEGER | Código do colaborador |
| `data` | CHAR(10) | `DD/MM/AAAA` |
| `tipo` | INTEGER | 1 falta, 2 atestado, 3 falta removida |

São apagadas quando o colaborador é excluído, pois o SQLite pode reaproveitar o código dele.

## pontos.bd, tabela `feriados`

| Coluna | Tipo | Observação |
|---|---|---|
| `cod` | INTEGER | Chave primária |
| `dia`, `mes`, `ano` | INTEGER | Data do feriado |
| `nome` | CHAR(40) | |
| `anual` | INTEGER | 1 se vale também para os anos seguintes |

## Backups

Cada arquivo em `backups/` é uma cópia completa de `pontos.bd`. Para restaurar, feche o sistema, guarde
uma cópia do `pontos.bd` atual e substitua-o pelo backup. **Tudo o que foi gravado depois do backup
deixa de aparecer**, então faça isso só para consultar ou gerar planilhas antigas e depois volte ao
arquivo atual. Os backups não são apagados automaticamente.

## Atualização de versões antigas

As tabelas novas são criadas sozinhas. Atestados que versões antigas gravavam só na planilha são
levados para o banco quando ela é regerada ou atualizada. Faltas lançadas à mão em dias **com**
pontos não são, pois não dá para diferenciá-las de faltas já corrigidas. Lance-as de novo.

## senha.json

```json
{"senha": "pbkdf2_sha256$600000$..."}
```

Arquivos antigos também têm o campo `confirn`, que não é mais usado.

## Senhas

As senhas dos colaboradores e do administrador são gravadas como hash (PBKDF2-SHA256 com sal), do qual
não dá para obter a senha original. Por isso ninguém consegue consultar uma senha esquecida, só definir
outra.

Senhas em texto puro de versões antigas são convertidas na primeira abertura, e continuam valendo.
**Depois disso, a versão antiga do sistema não reconhece mais as senhas**: para voltar a ela, é preciso
restaurar cópias de `colab.bd` e `senha.json` feitas antes da atualização.

Se a senha de administrador for esquecida, feche o sistema, apague `senha.json` e cadastre outra.

## controle_de_ponto.xlsx

| Local | Uso |
|---|---|
| 1ª aba, `C4` | Primeiro dia do mês, preenchido pelo sistema |
| 2ª aba, `D4` | Nome do colaborador, preenchido pelo sistema |
| 2ª aba, `A7:A37` | Tipo do dia; o sistema escreve `F` nos feriados |
| 2ª aba, `D7:G37` | Horários; o dia 1 fica na linha 7 |
| 2ª aba, `T6:V13` | Carga horária por dia da semana |

A lista de feriados da 1ª aba não é usada: os feriados vêm do banco.

As demais colunas são fórmulas do modelo. O código depende da ordem das abas e dessas posições.
