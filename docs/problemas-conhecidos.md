# Problemas conhecidos

Levantamento de 19/12/2026. Salvo indicação contrária, cada item foi confirmado executando o
sistema ou conferindo o código. Os cálculos da planilha foram conferidos no LibreOffice.

Os números são fixos: os que faltam na sequência (P1, P3, P8 e P9) já foram resolvidos.

## Prioridade alta: resultado errado ou perda de dados

### P2. Atestado conta como atraso
Na planilha, um dia com "Falta com Atestado" soma a carga horária inteira (8h) em "Atrasos", igual a
uma falta sem justificativa.
**Ajuste:** mudar a fórmula da coluna K do modelo para ignorar atestados.

### P4. Os pontos são ligados ao nome, e não ao código do colaborador
- Renomear um colaborador faz os pontos antigos deixarem de aparecer na planilha dele.
- Dois colaboradores podem ter o mesmo nome. Nesse caso, dividem os pontos, e a senha e o código
  usados são sempre de um só.
- Excluir um colaborador mantém os pontos dele no banco.

**Ajuste:** gravar o código do colaborador em `pontos` e impedir nomes repetidos.

### P5. Alterar só o nome do colaborador apaga a senha dele
O duplo clique não preenche a senha, e "Alterar" grava o campo vazio. Depois disso, o colaborador
recebe "Colaborador não encontrado" ao registrar o ponto.
**Contorno:** sempre digitar a senha ao alterar.
**Ajuste:** manter a senha atual quando o campo estiver vazio.

### P6. Qualquer pessoa pode ver os pontos de todos
"Gerenciar Dados" e "Gerenciar Colaboradores" abrem sem senha. As alterações já exigem senha.
**Ajuste:** pedir a senha ao abrir essas janelas.

### P7. "Remover dados antigos" apaga sem avisar o que será perdido
Na virada do mês, apaga inclusive o mês que acabou de terminar, mesmo que as planilhas dele ainda
não tenham sido geradas. Não há confirmação além da senha, nem como desfazer.

Além disso, gerar de novo a planilha de um mês cujos pontos foram apagados substitui os horários
por faltas. Lançar faltas, atestados e feriados nesse mês é seguro, pois só altera os dias
envolvidos.
**Ajuste:** mostrar quantos pontos serão apagados, pedir confirmação e fazer um backup antes.

## Prioridade média: incompleto ou confuso

### P10. Senhas em texto puro
As senhas em `colab.bd` e `senha.json` podem ser lidas por quem tiver acesso aos arquivos. Versões
antigas deles continuam no histórico do git.
**Ajuste:** gravar apenas o hash, trocar as senhas já usadas e avaliar a limpeza do histórico.

### P11. O formulário do administrador não valida horário, data nem nome
Um horário como `08:00`, em vez de `0800`, é aceito, mas depois interrompe a geração das planilhas
sem nenhum aviso na tela. O mesmo vale para a atualização das planilhas ao lançar faltas e feriados.
**Ajuste:** usar nesse campo a mesma validação da tela principal.

### P12. O total de "Ocorrências" da planilha é sempre zero
A fórmula conta células com o texto "FALTA", mas o sistema escreve "Falta sem Justificativa".

### P13. Dia com registro incompleto é descontado sem aviso
Se só a entrada foi registrada, a planilha considera 0h trabalhadas e 8h de atraso.

### P14. Erros inesperados não aparecem para o usuário
Eles só vão para o terminal, e a tela parece não responder. Um caso provável, ainda não testado, é
gerar a planilha no Windows enquanto ela está aberta no Excel. Ao lançar faltas, atestados e
feriados esse caso já é avisado.

### P15. "Alterar" e "Excluir" confirmam sucesso mesmo sem código
Com o código vazio ou inexistente, nada muda, mas a mensagem diz que deu certo.

## Prioridade baixa: melhorias

- **P16.** Alterar um ponto não guarda o valor anterior. Perde-se, por exemplo, que ele era manual.
- **P17.** A planilha não indica quais horários foram digitados à mão.
- **P18.** O registro automático confia no relógio do computador, que pode ser alterado.
- **P19.** Turnos que passam da meia-noite não são suportados, pois o ponto pertence ao dia atual.
- **P20.** O adicional noturno tem coluna na planilha, mas não é calculado.
- **P21.** "Gerenciar Dados" mostra o momento como número, e a busca não tem botão para voltar à
  lista completa.
- **P22.** O menu "Sobre" está vazio.
- **P23.** Não há backup automático nem testes automatizados.
