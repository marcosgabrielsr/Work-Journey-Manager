"""Controller da janela de pontos."""
from controllers.faltas_controller import FaltasController
from models.ponto import ORIGEM_ADMIN, ORIGEM_AUTOMATICA, ORIGEM_MANUAL
from views.componentes import avisar
from views.pontos_view import PontosView

# A posição de cada texto é o tipo gravado no banco de dados
MOMENTOS = ("inicio", "saida almoço", "volta almoço", "fim")

# Texto mostrado na tabela. Pontos antigos, sem origem gravada, ficam em branco.
ORIGENS = {
    ORIGEM_AUTOMATICA: "Automático",
    ORIGEM_MANUAL: "Manual",
    ORIGEM_ADMIN: "Administrador",
}


class PontosController:
    def __init__(self, master, pontos, colaboradores, planilhas, senha):
        self.model = pontos
        self.senha = senha
        nomes = colaboradores.listar_nomes()
        self.view = PontosView(master, self, nomes, MOMENTOS)
        self.faltas = FaltasController(self.view, planilhas, nomes)
        self._mostrar(self.model.buscar())

    def _mostrar(self, pontos):
        linhas = [(*dados, ORIGENS.get(origem, ""), registrado_em or "")
                  for *dados, origem, registrado_em in pontos]
        self.view.mostrar(linhas, destaque=ORIGENS[ORIGEM_MANUAL])

    def _atualizar(self):
        self.view.limpar()
        self._mostrar(self.model.buscar())

    def _ler_dados(self):
        """Retorna os dados do formulário, ou None (com aviso) se faltar o momento."""
        dados = self.view.obter_dados()
        if dados[-1] < 0:
            avisar("Selecione o momento")
            return None
        return dados

    def adicionar(self):
        if not self.senha.autorizar(self.view):
            return
        dados = self._ler_dados()
        if dados:
            self.model.adicionar(*dados, ORIGEM_ADMIN)
            self._atualizar()
            avisar("Pontos adicionados")

    def alterar(self):
        if not self.senha.autorizar(self.view):
            return
        dados = self._ler_dados()
        if dados:
            self.model.alterar(self.view.obter_codigo(), *dados, ORIGEM_ADMIN)
            self._atualizar()
            avisar("Alteração realizada")

    def excluir(self):
        if not self.senha.autorizar(self.view):
            return
        self.model.excluir(self.view.obter_codigo())
        self._atualizar()
        avisar("Pontos excluídos")

    def buscar(self):
        nome, data = self.view.obter_filtros()
        if nome is None and data is None:
            avisar("Nenhum filtro selecionado")
            return
        self._mostrar(self.model.buscar(nome, data))
        self.view.limpar()

    def remover_dados_antigos(self):
        if not self.senha.autorizar(self.view):
            return
        self.model.remover_meses_anteriores()
        self._atualizar()
        avisar("Dados Removidos")

    def abrir_atestado(self):
        self.faltas.abrir_atestado()

    def abrir_adicionar_falta(self):
        self.faltas.abrir_adicionar()

    def abrir_remover_faltas(self):
        self.faltas.abrir_remover()
