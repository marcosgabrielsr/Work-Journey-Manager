"""Controller da janela de geração de planilhas."""
from controllers.previa_controller import PreviaController
from models.feriado import calcular_nacionais
from views.componentes import avisar, perguntar, resumir
from views.planilha_view import PlanilhaView


class PlanilhaController:
    def __init__(self, master, planilhas, feriados, ocorrencias, colaboradores, pontos):
        self.model = planilhas
        self.feriados = feriados
        self.ocorrencias = ocorrencias
        self.colaboradores = colaboradores
        self.pontos = pontos
        self.view = PlanilhaView(master, self.gerar, self.prever)

    @staticmethod
    def _ler_mes(mes, ano):
        """Retorna (mês, ano), ou avisa e retorna None."""
        if not mes or not 1 <= int(mes) <= 12 or len(ano) != 4 or int(ano) < 1900:
            avisar("Informe um mês e um ano válidos")
            return None
        return int(mes), int(ano)

    def _oferecer_nacionais(self, ano):
        # A senha de administrador já foi pedida para abrir esta janela
        if self.feriados.faltam_nacionais(ano) and perguntar(
                f"Os feriados nacionais de {ano} ainda não foram cadastrados, e esses dias "
                "podem virar falta.\n\nCadastrar agora para todos os colaboradores?"):
            self.model.atualizar_dias(self.feriados.adicionar(calcular_nacionais(ano)))

    def prever(self, mes, ano):
        periodo = self._ler_mes(mes, ano)
        if not periodo:
            return
        if not self.colaboradores.listar_nomes():
            avisar("Não há colaboradores cadastrados")
            return
        self._oferecer_nacionais(periodo[1])
        PreviaController(self.view, *periodo, self.colaboradores, self.pontos, self.ocorrencias,
                         self.model, ao_gerar=lambda: self._gerar(*periodo))

    def gerar(self, mes, ano):
        periodo = self._ler_mes(mes, ano)
        if periodo:
            self._oferecer_nacionais(periodo[1])
            self._gerar(*periodo)

    def _gerar(self, mes, ano):
        invalidos = [f"{nome}: {horario or '(vazio)'} em {data}"
                     for nome in self.colaboradores.listar_nomes()
                     for data, horario in self.pontos.horarios_invalidos(nome, mes, ano)]
        if invalidos:
            avisar("As planilhas não foram geradas, pois há horários inválidos. Corrija-os na "
                   "pré-visualização ou em Gerenciar Dados:\n\n" + resumir(invalidos))
            return

        # Sem isto, os horários dessas planilhas seriam trocados por faltas
        manter = self.model.com_horarios_so_na_planilha(mes, ano)
        if manter:
            aviso = ("Os pontos destes colaboradores não estão mais no banco, mas os horários estão "
                     f"na planilha atual:\n\n{resumir(manter)}\n\nEssas planilhas serão mantidas "
                     "como estão. Para gerá-las de novo, recupere antes os pontos da pasta backups.")
            if len(manter) == len(self.colaboradores.listar_nomes()):
                avisar(aviso)
                return
            if not perguntar(f"{aviso}\n\nGerar as planilhas dos demais?"):
                return

        falhas = self.model.gerar_todas(mes, ano, exceto=manter)
        if falhas:
            # A janela continua aberta para tentar de novo
            avisar("Estas planilhas não puderam ser gravadas. Se estiverem abertas no Excel, "
                   f"feche-as e gere de novo:\n\n{resumir(falhas)}")
            return
        # Fecha também a pré-visualização, se estiver aberta
        self.view.destroy()
        avisar("Planilhas criadas")
