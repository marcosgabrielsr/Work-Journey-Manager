"""Controller das janelas de atestado e de adicionar/remover faltas."""
from datetime import datetime

from views.componentes import avisar, formatar_data_ou_mes
from views.faltas_view import FaltasView


class FaltasController:
    def __init__(self, master, planilhas, colaboradores):
        self.master = master
        self.model = planilhas
        self.colaboradores = colaboradores

    def abrir_atestado(self):
        FaltasView(self.master, "Adicionar atestado", "Adicionar atestado",
                   self.colaboradores, self.adicionar_atestado)

    def abrir_adicionar(self):
        FaltasView(self.master, "Adicionar Faltas Funcionário", "Adicionar faltas",
                   self.colaboradores, self.adicionar_falta)

    def abrir_remover(self):
        FaltasView(self.master, "Remover Faltas Funcionário", "Remover faltas",
                   self.colaboradores, self.remover_faltas, formatador=formatar_data_ou_mes)

    @staticmethod
    def _ler_data(nome, texto):
        """Converte a data digitada, ou avisa e retorna None se algo estiver errado."""
        try:
            data = datetime.strptime(texto, "%d/%m/%Y")
        except ValueError:
            data = None
        if not nome or data is None:
            avisar("Selecione o colaborador e informe uma data válida")
            return None
        return data

    def _localizar_planilha(self, view, nome, data):
        """Retorna o caminho da planilha, ou avisa, fecha a janela e retorna None."""
        caminho = self.model.localizar(nome, data.month, data.year)
        if caminho is None:
            view.destroy()
            avisar("Planilha não encontrada")
        return caminho

    def adicionar_atestado(self, view, nome, texto_data):
        data = self._ler_data(nome, texto_data)
        caminho = data and self._localizar_planilha(view, nome, data)
        if not caminho:
            return

        resultado = self.model.inserir_atestado(caminho, data.day)
        if resultado == self.model.SEM_FALTA:
            avisar("Não houve falta neste dia")
            return
        view.destroy()
        if resultado == self.model.ATESTADO_INSERIDO:
            avisar("Atestado adicionado")
        else:
            avisar("Atestado já adicionado")

    def adicionar_falta(self, view, nome, texto_data):
        data = self._ler_data(nome, texto_data)
        caminho = data and self._localizar_planilha(view, nome, data)
        if caminho:
            self.model.inserir_falta(caminho, data.day)
            view.destroy()
            avisar("Falta Adicionada")

    def remover_faltas(self, view, nome, texto_data):
        mes_inteiro = texto_data.startswith("*")
        data = self._ler_data(nome, texto_data.replace("*", "01"))
        if data is None:
            return

        if not mes_inteiro:
            # TODO: remover a falta de um único dia (a versão anterior também não fazia isso)
            avisar("Ainda não é possível remover a falta de um único dia.\n"
                   "Use */MM/AAAA para remover as faltas do mês inteiro.")
            return

        # Recria a planilha a partir dos pontos, sem marcar as faltas
        self.model.gerar(nome, data.month, data.year, marcar_faltas=False)
        view.destroy()
        avisar("Faltas removidas")
