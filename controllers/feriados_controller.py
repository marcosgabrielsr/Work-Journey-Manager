"""Controller da janela de feriados."""
from datetime import date, datetime

from models.feriado import calcular_facultativos, calcular_nacionais
from views.componentes import avisar, perguntar
from views.feriados_view import FeriadosView


class FeriadosController:
    def __init__(self, master, feriados, planilhas, senha):
        self.model = feriados
        self.planilhas = planilhas
        self.senha = senha
        self.view = FeriadosView(master, self, date.today().year)
        self.atualizar()

    def _ler_ano(self):
        ano = self.view.obter_ano()
        if len(ano) != 4 or int(ano) < 1900:
            avisar("Informe um ano válido")
            return None
        return int(ano)

    def atualizar(self):
        ano = self._ler_ano()
        if ano:
            self.view.mostrar([
                (cod, data.strftime("%d/%m/%Y"), nome, "Todo ano" if anual else "Não")
                for cod, data, nome, anual in self.model.listar(ano)])

    def adicionar(self):
        texto, nome, anual = self.view.obter_dados()
        try:
            data = datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            data = None
        if data is None or data.year < 1900 or not nome:
            avisar("Informe uma data válida e o nome do feriado")
            return
        existente = self.model.em(data)
        if existente:
            avisar(f"Este dia já é feriado: {existente}")
            return
        if not self.senha.autorizar(self.view):
            return

        self.model.adicionar({data: nome}, anual)
        self.view.limpar()
        self.view.mostrar_ano(data.year)
        self._concluir(self._datas(data, anual), "Feriado adicionado para todos os colaboradores")

    def adicionar_nacionais(self):
        ano = self._ler_ano()
        if not ano:
            return
        feriados = calcular_nacionais(ano)
        if perguntar(f"Os feriados nacionais de {ano} serão adicionados para todos os "
                     "colaboradores.\n\nIncluir também Carnaval e Corpus Christi?"):
            # Nesta ordem, o nome nacional prevalece se duas datas coincidirem
            feriados = calcular_facultativos(ano) | feriados
        if not self.senha.autorizar(self.view):
            return
        novas = self.model.adicionar(feriados)
        self._concluir(novas, f"{len(novas)} feriado(s) de {ano} adicionado(s)")

    def excluir(self):
        cod, ano = self.view.obter_selecionado(), self._ler_ano()
        if not ano:
            return
        selecionado = next((f for f in self.model.listar(ano) if f[0] == cod), None)
        if not selecionado:
            avisar("Selecione um feriado na lista")
            return
        _, data, nome, anual = selecionado
        if anual and not perguntar(f"{nome} se repete todo ano e será excluído de todos os anos.\n\n"
                                   "Deseja continuar?"):
            return
        if not self.senha.autorizar(self.view):
            return
        self.model.excluir(cod)
        self._concluir(self._datas(data, anual), "Feriado excluído")

    def _datas(self, data, anual):
        """Datas do feriado em todos os anos que já têm planilhas."""
        if not anual:
            return [data]
        datas = []
        for ano in self.planilhas.anos_com_planilhas():
            try:
                datas.append(data.replace(year=ano))
            except ValueError:
                pass  # 29/02 em ano que não é bissexto
        return datas

    def _concluir(self, datas, mensagem):
        self.atualizar()
        avisar(mensagem + aviso_de_falhas(self.planilhas.atualizar_dias(datas)))


def aviso_de_falhas(nomes):
    """Complemento de mensagem para planilhas que não puderam ser gravadas."""
    if not nomes:
        return ""
    return ("\n\nA informação foi salva, mas estas planilhas não puderam ser atualizadas: "
            + ", ".join(nomes) + ".\nFeche-as no Excel e gere as planilhas do mês novamente.")
