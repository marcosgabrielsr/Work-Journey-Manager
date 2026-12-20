"""Controller da janela de geração de planilhas."""
from models.feriado import calcular_nacionais
from views.componentes import avisar, perguntar, resumir
from views.planilha_view import PlanilhaView


class PlanilhaController:
    def __init__(self, master, planilhas, feriados, colaboradores, pontos):
        self.model = planilhas
        self.feriados = feriados
        self.colaboradores = colaboradores
        self.pontos = pontos
        self.view = PlanilhaView(master, self.gerar)

    def gerar(self, mes, ano):
        if not mes or not 1 <= int(mes) <= 12 or len(ano) != 4 or int(ano) < 1900:
            avisar("Informe um mês e um ano válidos")
            return
        mes, ano = int(mes), int(ano)

        invalidos = [f"{nome}: {horario or '(vazio)'} em {data}"
                     for nome in self.colaboradores.listar_nomes()
                     for data, horario in self.pontos.horarios_invalidos(nome, mes, ano)]
        if invalidos:
            avisar("As planilhas não foram geradas, pois há horários inválidos. Corrija-os em "
                   "Gerenciar Dados:\n\n" + resumir(invalidos))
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

        # A senha de administrador já foi pedida para abrir esta janela
        if self.feriados.faltam_nacionais(ano) and perguntar(
                f"Os feriados nacionais de {ano} ainda não foram cadastrados, e esses dias "
                "podem virar falta.\n\nCadastrar agora para todos os colaboradores?"):
            self.model.atualizar_dias(self.feriados.adicionar(calcular_nacionais(ano)))

        falhas = self.model.gerar_todas(mes, ano, exceto=manter)
        if falhas:
            # A janela continua aberta para tentar de novo
            avisar("Estas planilhas não puderam ser gravadas. Se estiverem abertas no Excel, "
                   f"feche-as e clique em Aplicar de novo:\n\n{resumir(falhas)}")
            return
        self.view.destroy()
        avisar("Planilhas criadas")
