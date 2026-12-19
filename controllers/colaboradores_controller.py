"""Controller da janela de colaboradores."""
from views.colaboradores_view import ColaboradoresView
from views.componentes import avisar


class ColaboradoresController:
    def __init__(self, master, colaboradores, ocorrencias, senha, ao_alterar):
        self.model = colaboradores
        self.ocorrencias = ocorrencias
        self.senha = senha
        self.ao_alterar = ao_alterar
        self.view = ColaboradoresView(master, self)
        self._atualizar()

    def _atualizar(self):
        self.view.mostrar(self.model.listar())
        self.view.limpar()
        self.ao_alterar()

    def adicionar(self):
        if not self.senha.autorizar(self.view):
            return
        _, nome, senha = self.view.obter_dados()
        if not nome or not senha:
            avisar("Preencha todos os campos!", "Erro no Cadastro")
            return
        self.model.adicionar(nome, senha)
        self._atualizar()
        avisar("Colaborador adicionado!")

    def alterar(self):
        if not self.senha.autorizar(self.view):
            return
        self.model.alterar(*self.view.obter_dados())
        self._atualizar()
        avisar("Alteração Confirmada!")

    def excluir(self):
        if not self.senha.autorizar(self.view):
            return
        codigo, _, _ = self.view.obter_dados()
        self.model.excluir(codigo)
        self.ocorrencias.excluir_do_colaborador(codigo)
        self._atualizar()
        avisar("Colaborador excluído!")
