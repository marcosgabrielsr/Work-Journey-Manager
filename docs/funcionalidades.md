# Funcionalidades

Descreve o comportamento atual. Os defeitos estão em
[problemas-conhecidos.md](problemas-conhecidos.md), citados aqui como P1, P2 etc.

## Quem pode fazer o quê

| Ação | Senha exigida |
|---|---|
| Registrar o próprio ponto (automático ou manual) | Do colaborador |
| Adicionar, alterar ou excluir colaboradores | De administrador |
| Adicionar, alterar ou excluir pontos | De administrador |
| Remover dados antigos | De administrador |
| Gerar planilhas | De administrador |
| Alterar a senha de administrador | De administrador (a atual) |
| Abrir "Gerenciar Colaboradores" e "Gerenciar Dados", buscar pontos | Nenhuma (P6) |
| Adicionar atestado, adicionar ou remover faltas | Nenhuma (P6) |

A senha de administrador é pedida a cada ação. Se ela ainda não existir, o sistema abre o
cadastro, e a ação precisa ser repetida depois.

## Registrar o ponto (tela principal)

O colaborador escolhe o nome e o momento, digita a senha e clica em **Gravar**. Os momentos são
início de turno, saída para almoço, retorno do almoço e fim de turno. O ponto vale sempre para o
dia atual.

O sistema verifica, nesta ordem:

1. O momento ainda não foi registrado hoje ("Ponto já gravado").
2. Um momento foi escolhido e todos os anteriores já foram registrados ("Verifique o turno").
3. O horário digitado, se houver, é válido.
4. O colaborador existe e tem senha ("Colaborador não encontrado").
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
o nome, mas não a senha (P5). A senha tem no máximo 20 caracteres. Para incluir, nome e senha são
obrigatórios. A lista da tela principal é atualizada na hora.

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
- **Remover dados antigos:** apaga todos os pontos que não são do mês atual. Gere as planilhas
  antes (P7).

## Planilhas

**Gerar Planilha** cria um arquivo por colaborador para o mês e o ano informados, a partir de
`controle_de_ponto.xlsx`:

- os quatro horários de cada dia são preenchidos, com 0 onde não houver ponto;
- dias sem nenhum ponto recebem "Falta sem Justificativa", exceto domingos;
- se a planilha já existir, ela é substituída (P1).

A própria planilha calcula horas trabalhadas, atrasos e horas extras. A carga horária do modelo é
de 8h de segunda a sexta, 4h no sábado e 0h no domingo.

## Faltas e atestados

Ficam em **Gerenciar Dados > Opções Avançadas**. Alteram apenas a planilha, nunca o banco de
pontos.

- **Adicionar atestado:** troca "Falta sem Justificativa" por "Falta com Atestado" no dia. Avisa se
  não houver falta ou se já houver atestado. A planilha precisa existir.
- **Adicionar falta:** marca a falta no dia e apaga os horários daquele dia na planilha. A planilha
  precisa existir.
- **Remover faltas:** com `*/MM/AAAA`, recria a planilha do mês sem marcar nenhuma falta (P1). A
  remoção de um único dia não está implementada (P8).
