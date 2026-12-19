"""Controller da janela de geração de planilhas."""
from views.componentes import avisar
from views.planilha_view import PlanilhaView


class PlanilhaController:
    def __init__(self, master, planilhas):
        self.model = planilhas
        self.view = PlanilhaView(master, self.gerar)

    def gerar(self, mes, ano):
        if not mes or not 1 <= int(mes) <= 12 or len(ano) != 4 or int(ano) == 0:
            avisar("Informe um mês e um ano válidos")
            return
        self.model.gerar_todas(int(mes), int(ano))
        self.view.destroy()
        avisar("Planilhas criadas")
