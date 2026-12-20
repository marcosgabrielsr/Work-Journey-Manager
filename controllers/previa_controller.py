"""Controller da pré-visualização das planilhas."""
from calendar import monthrange
from datetime import date

from models import ocorrencia as oc
from models.planilha import ATESTADO, FALTA, FERIADO
from models.ponto import ORIGEM_MANUAL, normalizar_horario
from views.componentes import avisar, formatar_horario, perguntar, perguntar_ou_cancelar, resumir
from views.previa_view import BRANCO, COR_ALTERADO, COR_INVALIDO, COR_MANUAL, PreviaView

DIAS_DA_SEMANA = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")


class PreviaController:
    """Não pede a senha ao salvar: ela já foi pedida para chegar a esta janela."""

    def __init__(self, master, mes, ano, colaboradores, pontos, planilhas, ao_gerar):
        self.mes, self.ano = mes, ano
        self.pontos = pontos
        self.planilhas = planilhas
        self.ao_gerar = ao_gerar
        self.nomes = colaboradores.listar_nomes()
        self.datas = [date(ano, mes, dia) for dia in range(1, monthrange(ano, mes)[1] + 1)]
        self.view = PreviaView(master, self, f"Horários de {mes:02d}/{ano}", self.nomes)
        self._carregar(self.nomes[0])

    # ---------------------------------------------------------------- carregar

    def _carregar(self, nome):
        self.nome = nome
        self.gravados = self.pontos.detalhes_do_mes(nome, self.mes, self.ano)
        self.ocorrencias, self.feriados = self.planilhas.contexto_do_mes(nome, self.mes, self.ano)

        # Pontos já removidos do banco: mostra a planilha, que será mantida como está
        da_planilha = self.planilhas.horarios_so_na_planilha(nome, self.mes, self.ano)
        self.editavel = not da_planilha

        self.originais = []
        for data in self.datas:
            if da_planilha:
                textos = [formatar_horario(f"{valor:04d}") if valor else ""
                          for valor in da_planilha[data]]
            else:
                textos = [formatar_horario(horario) if horario else ""
                          for horario, _, _ in self._gravados_no_dia(data)]
            self.originais.append(textos)

        aviso = "" if self.editavel else (
            "Só leitura: os pontos deste mês foram removidos do banco, e a planilha será mantida.")
        self.view.mostrar(nome, [(f"{data.day:02d}", DIAS_DA_SEMANA[data.weekday()], textos)
                                 for data, textos in zip(self.datas, self.originais)],
                          self.editavel, aviso)
        for linha in range(len(self.datas)):
            for coluna in range(4):
                self._pintar(linha, coluna)
            self._atualizar_situacao(linha)

    def _gravados_no_dia(self, data):
        """Retorna [(horário ou None, texto gravado, origem)] dos quatro momentos."""
        texto = data.strftime("%d/%m/%Y")
        return [self.gravados.get((texto, tipo), (None, "", None)) for tipo in range(4)]

    # ------------------------------------------------------------------ edição

    def ao_editar(self, linha, coluna):
        self._pintar(linha, coluna)
        self._atualizar_situacao(linha)

    def _alterada(self, linha, coluna):
        return self.view.obter_linha(linha)[coluna] != self.originais[linha][coluna]

    def _pintar(self, linha, coluna):
        texto = self.view.obter_linha(linha)[coluna]
        _, gravado, origem = self._gravados_no_dia(self.datas[linha])[coluna]
        if texto and normalizar_horario(texto) is None:
            cor = COR_INVALIDO
        elif self._alterada(linha, coluna):
            cor = COR_ALTERADO
        elif gravado and not texto:
            cor = COR_INVALIDO
        else:
            cor = COR_MANUAL if origem == ORIGEM_MANUAL else BRANCO
        self.view.pintar_celula(linha, coluna, cor)

    def _atualizar_situacao(self, linha):
        self.view.mostrar_situacao(linha, *self._descrever(linha))

    def _descrever(self, linha):
        """Retorna (texto, tipo) com o que a planilha vai mostrar no dia."""
        data, textos = self.datas[linha], self.view.obter_linha(linha)
        for coluna, (horario, gravado, _) in enumerate(self._gravados_no_dia(data)):
            if gravado and horario is None and not textos[coluna]:
                return f"Horário inválido no banco: {gravado}", "erro"

        if any(texto and normalizar_horario(texto) is None for texto in textos):
            return "Horário inválido", "erro"

        preenchidos = sum(1 for texto in textos if texto)
        # O mesmo cálculo da planilha, com o que está na tela
        situacao = self.planilhas.calcular_situacao(data, textos, self.ocorrencias, self.feriados)
        if situacao == FERIADO:
            return f"Feriado: {self.feriados[data]}", "feriado"
        if situacao in (FALTA, ATESTADO):
            ignorados = " (horários ignorados)" if preenchidos else ""
            return situacao + ignorados, "erro" if situacao == FALTA else "atencao"
        if 0 < preenchidos < 4:
            return "Registro incompleto", "atencao"
        if data in self.feriados:
            return f"Feriado trabalhado: {self.feriados[data]}", "feriado"
        if not preenchidos and self.ocorrencias.get(data.strftime("%d/%m/%Y")) == oc.ABONO:
            return "Falta removida", "normal"
        return "", "normal"

    # ------------------------------------------------------------------ salvar

    def _alteracoes(self):
        """Retorna {(linha, coluna): texto} das células alteradas."""
        return {(linha, coluna): texto
                for linha in range(len(self.datas))
                for coluna, texto in enumerate(self.view.obter_linha(linha))
                if texto != self.originais[linha][coluna]}

    def salvar(self):
        """Grava as alterações na tela. Retorna False se não for possível ou desejado."""
        alteracoes = self._alteracoes()
        if not alteracoes:
            return True

        for (linha, coluna), texto in alteracoes.items():
            if texto and normalizar_horario(texto) is None:
                avisar(f"O horário {texto} do dia {self.datas[linha]:%d/%m} é inválido. "
                       "Use o formato HH:MM.")
                self.view.focar_celula(linha, coluna)
                return False

        fora_de_ordem = []
        for linha in sorted({linha for linha, _ in alteracoes}):
            horarios = [texto for texto in self.view.obter_linha(linha) if texto]
            if horarios != sorted(horarios):
                fora_de_ordem.append(f"{self.datas[linha]:%d/%m}: {', '.join(horarios)}")
        if fora_de_ordem and not perguntar(
                "Há dias com horários fora de ordem:\n\n" + resumir(fora_de_ordem)
                + "\n\nSalvar mesmo assim?"):
            return False

        self.pontos.definir_horarios(self.nome, {
            (self.datas[linha].strftime("%d/%m/%Y"), coluna): normalizar_horario(texto)
            for (linha, coluna), texto in alteracoes.items()})
        self._carregar(self.nome)
        return True

    def _resolver_pendencias(self):
        """Pergunta o que fazer com o que não foi salvo. Retorna False para continuar aqui."""
        alteracoes = self._alteracoes()
        if not alteracoes:
            return True
        resposta = perguntar_ou_cancelar(
            f"Há {len(alteracoes)} alteração(ões) não salva(s) de {self.nome}.\n\nDeseja salvar?")
        if resposta is None:
            return False
        return self.salvar() if resposta else True

    # --------------------------------------------------------------- navegação

    def _ir_para(self, nome):
        if nome != self.nome and self._resolver_pendencias():
            self._carregar(nome)
        else:
            self.view.cb_colaborador.set(self.nome)

    def escolher(self):
        self._ir_para(self.view.obter_colaborador())

    def anterior(self):
        self._ir_para(self.nomes[self.nomes.index(self.nome) - 1])

    def proximo(self):
        self._ir_para(self.nomes[(self.nomes.index(self.nome) + 1) % len(self.nomes)])

    def fechar(self):
        if self._resolver_pendencias():
            self.view.destroy()

    def gerar(self):
        if self._resolver_pendencias():
            self.ao_gerar()
