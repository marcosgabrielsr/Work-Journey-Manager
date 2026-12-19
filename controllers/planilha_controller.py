"""Controller da janela de geração de planilhas."""
from models.feriado import calcular_nacionais
from views.componentes import avisar, perguntar
from views.planilha_view import PlanilhaView


class PlanilhaController:
    def __init__(self, master, planilhas, feriados):
        self.model = planilhas
        self.feriados = feriados
        self.view = PlanilhaView(master, self.gerar)

    def gerar(self, mes, ano):
        if not mes or not 1 <= int(mes) <= 12 or len(ano) != 4 or int(ano) < 1900:
            avisar("Informe um mês e um ano válidos")
            return
        mes, ano = int(mes), int(ano)

        # A senha de administrador já foi pedida para abrir esta janela
        if self.feriados.faltam_nacionais(ano) and perguntar(
                f"Os feriados nacionais de {ano} ainda não foram cadastrados, e esses dias "
                "podem virar falta.\n\nCadastrar agora para todos os colaboradores?"):
            self.model.atualizar_dias(self.feriados.adicionar(calcular_nacionais(ano)))

        self.model.gerar_todas(mes, ano)
        self.view.destroy()
        avisar("Planilhas criadas")
