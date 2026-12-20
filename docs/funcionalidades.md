# Funcionalidades

Descreve o comportamento atual. Os defeitos estão em
[problemas-conhecidos.md](problemas-conhecidos.md), citados aqui como P1, P2 etc.

## Quem pode fazer o quê

| Ação | Senha exigida |
|---|---|
| Registrar o próprio ponto (automático ou manual) | Do colaborador |
| Alterar a própria senha | Do colaborador (a atual) |
| Adicionar, alterar ou excluir colaboradores | De administrador |
| Adicionar, alterar ou excluir pontos | De administrador |
| Remover dados antigos | De administrador |
| Gerar planilhas | De administrador |
| Adicionar ou excluir feriados | De administrador |
| Adicionar atestado, adicionar ou remover faltas | De administrador |
| Alterar a senha de administrador | De administrador (a atual) |
| Abrir "Gerenciar Colaboradores" e "Gerenciar Dados" | De administrador |
| Abrir "Gerenciar Feriados" para consulta | Nenhuma |

A senha de administrador é pedida para abrir a janela e de novo a cada alteração. Se ela ainda não existir, o sistema abre o
cadastro, e a ação precisa ser repetida depois.

## Erros inesperados

O sistema mostra um aviso e grava os detalhes, com data e hora, em `erros.log`. Ao gerar planilhas, se
alguma não puder ser gravada, por exemplo por estar aberta no Excel, as demais são geradas, e o sistema
diz quais faltaram.

## Registrar o ponto (tela principal)

O colaborador escolhe o nome e o momento, digita a senha e clica em **Gravar**. Os momentos são
início de turno, saída para almoço, retorno do almoço e fim de turno. O ponto vale sempre para o
dia atual.

O sistema verifica, nesta ordem:

1. O momento ainda não foi registrado hoje ("Ponto já gravado").
2. Um momento foi escolhido e todos os anteriores já foram registrados ("Verifique o turno").
3. O horário digitado, se houver, é válido.
4. O colaborador existe ("Colaborador não encontrado") e tem senha ("Colaborador sem senha").
5. A senha está correta ("Senha inválida").

### Horário automático e manual

Por padrão é gravada a hora do computador. Marcando **Digitar o horário**, o colaborador informa
a hora, para casos como o computador demorar a ligar. O horário digitado é recusado se:

- não for uma hora completa e válida (`HH:MM`);
- for maior que a hora atual;
- for menor que o horário do momento anterior.

Não há limite de quanto tempo depois um horário pode ser digitado, desde que seja no mesmo dia.
A diferença fica visível em "Gerenciar Dados". Dias anteriores dependem do administrador.

## Gerenciar Colaboradores

Lista os colaboradores e permite incluir, alterar e excluir. Um duplo clique preenche o código e
o nome, mas não a senha. A senha tem no máximo 20 caracteres. A lista da tela principal é
atualizada na hora.

- **Novo:** nome e senha são obrigatórios, e o nome não pode estar em uso.
- **Alterar:** com a senha em branco, a atual é mantida. Ao mudar o nome, os pontos acompanham. As
  planilhas já geradas continuam com o nome antigo até serem geradas de novo. Se já existirem pontos
  com o nome novo, o sistema pergunta antes de juntá-los.
- **Excluir:** remove o colaborador, suas faltas e seus atestados, mas não os pontos (P4).

## Alterar a própria senha

Em **Utilitários > Alterar Minha Senha**, o colaborador escolhe o nome, informa a senha atual e
digita a nova duas vezes. Quem esqueceu a senha precisa pedir uma nova ao administrador, em
"Gerenciar Colaboradores".

## Gerenciar Dados (pontos)

Mostra todos os pontos. O momento aparece como número, de 0 (início) a 3 (fim). Um duplo clique
preenche o formulário.

| Origem | Significado |
|---|---|
| Automático | Hora do computador |
| Manual (linha amarela) | Hora digitada pelo colaborador |
| Administrador | Ponto incluído ou alterado nesta tela |
| (vazio) | Ponto gravado antes de esta informação existir |

**Registrado em** é o momento real em que o ponto foi gravado ou alterado pela última vez.
Exemplo: horário `0800`, origem Manual e registrado em `10/07/2025 09:15` significa que o
colaborador digitou 08:00 às 09:15.

Se o administrador altera um ponto, a origem passa a "Administrador" e a hora do registro é
atualizada. Os valores anteriores não são guardados.

- **Buscar:** filtra por nome, por data ou pelos dois, conforme as opções marcadas. A data pode
  ser parcial: `05/07` encontra esse dia em qualquer ano. Para voltar à lista completa, reabra a
  janela.
- **Alterar e excluir:** exigem um ponto existente, escolhido com um duplo clique.
- **Adicionar e alterar:** exigem colaborador, horário, data e momento válidos.
- **Remover dados antigos:** apaga todos os pontos que não são do mês atual. Antes, mostra quantos
  serão apagados em cada mês e quais colaboradores ainda não têm a planilha, pede confirmação e a
  senha, e faz um backup. Se o backup falhar, nada é apagado. O sistema só confere se a planilha
  existe: se ela foi gerada antes do fim do mês, gere-a de novo antes de remover.

## Planilhas

**Gerar Planilha** cria um arquivo por colaborador para o mês e o ano informados, a partir de
`controle_de_ponto.xlsx` e do que está no banco. Se a planilha já existir, ela é recriada, e as
faltas, os atestados e os feriados são mantidos.

Se houver algum horário inválido no mês, gravado por uma versão antiga, o sistema mostra quais são e
não gera nenhuma planilha até que sejam corrigidos.

Se os pontos de alguém já foram removidos do banco, mas os horários ainda estão na planilha, ela é
mantida como está, e o sistema oferece gerar só as dos demais. Para gerá-la de novo, recupere antes os
pontos do [backup](dados.md#backups).

Se nenhum feriado nacional do ano estiver cadastrado, o sistema oferece cadastrá-los antes.

A situação de cada dia é definida nesta ordem:

| Condição | Resultado na planilha |
|---|---|
| Feriado, sem pontos | "Feriado" (verde), sem atraso |
| Feriado, com pontos | Horários normais, e todas as horas contam como extras |
| Atestado lançado | "Falta com Atestado" (azul) |
| Falta lançada | "Falta sem Justificativa" (vermelho), mesmo que haja pontos |
| Falta removida | Horários do dia, ou 0, sem falta |
| Sem pontos, até hoje, exceto domingo | "Falta sem Justificativa" |
| Demais casos | Horários do dia, com 0 onde não houver ponto |

A própria planilha calcula horas trabalhadas, atrasos e horas extras. A carga horária do modelo é
de 8h de segunda a sexta, 4h no sábado e 0h em domingos e feriados.

### Pré-visualização

Em **Gerenciamento > Gerar Planilha**, informe o mês e o ano e clique em **Pré-visualizar**. A janela mostra
os quatro horários de cada dia de um colaborador e, na coluna "Situação", o que a planilha vai mostrar:
falta, atestado, feriado ou registro incompleto.

- **Trocar de colaborador:** pela lista ou com "Anterior" e "Próximo". Se houver alterações não salvas, o
  sistema pergunta o que fazer com elas.
- **Editar:** digite o horário na célula; apagar o conteúdo exclui o ponto. As setas para cima e para baixo
  e a tecla Enter mudam de dia. A situação é recalculada enquanto se digita.
- **Faltas e atestados:** o botão **Mudar**, no fim de cada linha, permite marcar falta, adicionar atestado ou
  remover, com as mesmas regras de "Gerenciar Dados". O que ainda não foi salvo aparece com um `*` e pode ser
  desfeito no mesmo botão. Em feriados, o botão fica desabilitado.
- **Salvar:** grava de uma vez todas as alterações do colaborador. Os horários ficam com origem "Administrador". Horários
  inválidos não são aceitos, e horários fora de ordem pedem confirmação. A senha não é pedida de novo, pois
  já foi usada para chegar a esta janela.
- **Gerar planilhas:** gera as de **todos** os colaboradores.

| Cor da célula | Significado |
|---|---|
| Amarelo | Digitado pelo próprio colaborador |
| Azul | Alterado e ainda não salvo |
| Vermelho | Horário inválido |

Se os pontos do mês já foram removidos
do banco, a janela mostra os horários da planilha, só para leitura.

## Feriados

Em **Gerenciamento > Gerenciar Feriados**. Cada feriado é definido uma única vez e vale para todos os
colaboradores. Adicionar e excluir exigem a senha de administrador.

- **Adicionar nacionais:** calcula e cadastra os feriados nacionais do ano mostrado, inclusive a
  Sexta-feira Santa, cuja data muda. O sistema pergunta se deve incluir Carnaval (segunda e terça)
  e Corpus Christi, que não são feriados nacionais.
- **Adicionar:** para feriados estaduais, municipais ou da loja. Com **Repetir todo ano**, vale
  também para os anos seguintes.
- **Excluir:** remove o feriado selecionado. Um feriado que se repete é removido de todos os anos.

As planilhas que já existem são atualizadas na hora, só nos dias envolvidos.

## Faltas e atestados

Ficam na [pré-visualização](#pré-visualização) e em **Gerenciar Dados > Opções Avançadas**, que também permite
remover as faltas do mês inteiro. Exigem a senha de administrador. São gravados no
banco. Se a planilha do mês já existir, o dia é atualizado nela; se não, a informação entra quando
ela for gerada.

- **Adicionar atestado:** justifica a falta do dia. Também aceita dias futuros, para atestados de
  vários dias. Não é aceito em feriado, em domingo sem falta lançada ou em dia com pontos.
- **Adicionar falta:** marca falta no dia, mesmo com pontos registrados. Os pontos continuam no
  banco e voltam à planilha se a falta for removida. Não é aceito em feriado.
- **Remover faltas:** com `DD/MM/AAAA`, remove a falta ou o atestado daquele dia. Com `*/MM/AAAA`,
  remove todas as faltas do mês até hoje e mantém os atestados.
