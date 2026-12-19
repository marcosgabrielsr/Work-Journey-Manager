"""Controller da janela de colaboradores."""
from views.colaboradores_view import ColaboradoresView
from views.componentes import avisar, perguntar


class ColaboradoresController:
    def __init__(self, master, colaboradores, pontos, ocorrencias, planilhas, senha,
                 ao_alterar):
        self.model = colaboradores
        self.pontos = pontos
        self.ocorrencias = ocorrencias
        self.planilhas = planilhas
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
        if self.model.nome_em_uso(nome):
            avisar("Já existe um colaborador com esse nome", "Erro no Cadastro")
            return
        self.model.adicionar(nome, senha)
        self._atualizar()
        avisar("Colaborador adicionado!")

    def alterar(self):
        if not self.senha.autorizar(self.view):
            return
        codigo, nome, senha = self.view.obter_dados()
        nome_atual = self._obter_nome_atual(codigo)
        if nome_atual is None:
            return
        if not nome:
            avisar("Informe o nome do colaborador")
            return
        if nome != nome_atual and not self._renomear(int(codigo), nome_atual, nome):
            return
        # Com a senha em branco, a atual é mantida
        if senha:
            self.model.definir_senha(codigo, senha)
        self._atualizar()
        avisar("Alteração Confirmada!")

    def _obter_nome_atual(self, codigo):
        """Retorna o nome do colaborador com esse código, ou avisa e retorna None."""
        nome = self.model.obter_nome(codigo)
        if nome is None:
            avisar("Selecione um colaborador na lista com um duplo clique")
        return nome

    def _renomear(self, codigo, antigo, novo):
        """Muda o nome e leva os pontos junto. Retorna False se não for possível."""
        if self.model.nome_em_uso(novo, exceto=codigo):
            avisar("Já existe um colaborador com esse nome")
            return False
        if self.model.nome_em_uso(antigo, exceto=codigo):
            avisar("Há mais de um colaborador com o nome atual, e não é possível saber de quem "
                   "são os pontos.\nNenhuma alteração foi feita.")
            return False
        # Pontos de alguém excluído ou renomeado em uma versão antiga do sistema
        if novo.lower() != antigo.lower() and self.pontos.buscar(novo) and not perguntar(
                f"Já existem pontos gravados com o nome {novo}. Eles passarão a ser deste "
                "colaborador.\n\nDeseja continuar?"):
            return False

        self.planilhas.importar_todos_atestados(antigo)
        self.model.renomear(codigo, novo)
        self.pontos.renomear_colaborador(antigo, novo)
        return True

    def excluir(self):
        if not self.senha.autorizar(self.view):
            return
        codigo, _, _ = self.view.obter_dados()
        if self._obter_nome_atual(codigo) is None:
            return
        self.model.excluir(codigo)
        self.ocorrencias.excluir_do_colaborador(codigo)
        self._atualizar()
        avisar("Colaborador excluído!")
