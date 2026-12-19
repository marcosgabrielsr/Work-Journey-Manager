# Problemas conhecidos

Levantamento de 19/12/2026. Salvo indicação contrária, cada item foi confirmado executando o
sistema ou conferindo o código. Os cálculos da planilha foram conferidos no LibreOffice.

## Prioridade alta: resultado errado ou perda de dados

### P1. Gerar a planilha de novo apaga atestados e faltas manuais
Eles só existem dentro do arquivo `.xlsx`, que é recriado do zero. "Remover faltas" do mês inteiro
causa o mesmo.
**Ajuste:** guardar faltas e atestados no banco e aplicá-los ao gerar a planilha.

### P2. Atestado conta como atraso
Na planilha, um dia com "Falta com Atestado" soma a carga horária inteira (8h) em "Atrasos", igual a
uma falta sem justificativa.
**Ajuste:** mudar a fórmula da coluna K do modelo para ignorar atestados.

### P3. Feriados não são reconhecidos
As fórmulas procuram um intervalo chamado `rngFeriados`, que não existe no modelo. Além disso, as
datas listadas são de 2017 e 2018. O feriado é tratado como dia comum e, sem ponto, vira falta, pois
o código também não conhece feriados.
**Ajuste:** ter uma lista de feriados atualizada, usada pelo código e pelo modelo.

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

### P6. Telas e ações administrativas sem senha
Qualquer pessoa pode ver os pontos de todos, adicionar atestados e adicionar ou remover faltas.
**Ajuste:** pedir a senha ao abrir essas janelas.

### P7. "Remover dados antigos" apaga sem avisar o que será perdido
Na virada do mês, apaga inclusive o mês que acabou de terminar, mesmo que as planilhas dele ainda
não tenham sido geradas. Não há confirmação além da senha, nem como desfazer.
**Ajuste:** mostrar quantos pontos serão apagados, pedir confirmação e fazer um backup antes.

## Prioridade média: incompleto ou confuso

### P8. Não é possível remover a falta de um único dia
Nunca foi implementado. O sistema avisa e sugere o mês inteiro (`*/MM/AAAA`).

### P9. Dias que ainda não chegaram viram falta
Gerar a planilha antes de o mês terminar marca os dias futuros como "Falta sem Justificativa".
**Ajuste:** marcar faltas apenas até o dia anterior ao atual.

### P10. Senhas em texto puro
As senhas em `colab.bd` e `senha.json` podem ser lidas por quem tiver acesso aos arquivos. Versões
antigas deles continuam no histórico do git.
**Ajuste:** gravar apenas o hash, trocar as senhas já usadas e avaliar a limpeza do histórico.

### P11. O formulário do administrador não valida horário, data nem nome
Um horário como `08:00`, em vez de `0800`, é aceito, mas depois interrompe a geração das planilhas
sem nenhum aviso na tela.
**Ajuste:** usar nesse campo a mesma validação da tela principal.

### P12. O total de "Ocorrências" da planilha é sempre zero
A fórmula conta células com o texto "FALTA", mas o sistema escreve "Falta sem Justificativa".

### P13. Dia com registro incompleto é descontado sem aviso
Se só a entrada foi registrada, a planilha considera 0h trabalhadas e 8h de atraso.

### P14. Erros inesperados não aparecem para o usuário
Eles só vão para o terminal, e a tela parece não responder. Um caso provável, ainda não testado, é
gerar a planilha no Windows enquanto ela está aberta no Excel.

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
