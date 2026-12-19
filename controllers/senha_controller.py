"""Controller da senha de administrador."""
from views.componentes import avisar
from views.senha_view import AlterarSenhaView, SenhaView


class SenhaController:
    def __init__(self, senha):
        self.model = senha

    def autorizar(self, master):
        """Pede a senha de administrador e retorna True se ela estiver correta.

        Se ainda não houver senha, abre o cadastro e não autoriza a ação.
        """
        if not self.model.existe():
            self._cadastrar(master)
            return False

        digitada = SenhaView(master, "Confirmar Senha",
                             "Insira a senha para confirmar a ação: ", "Confirmar").pedir()
        autorizado = self.model.verificar(digitada)
        if not autorizado:
            avisar("Senha inválida")
        return autorizado

    def alterar(self, master):
        if not self.model.existe():
            self._cadastrar(master)
            return

        def confirmar(atual, nova):
            if self.model.verificar(atual):
                self.model.definir(nova)
                avisar("Alteração confirmada")
            else:
                avisar("Senha inválida")
            view.destroy()

        view = AlterarSenhaView(master, confirmar)

    def _cadastrar(self, master):
        nova = SenhaView(master, "Cadastrar Senha", "Insira a nova senha: ", "Cadastrar").pedir()
        if nova:
            self.model.definir(nova)
            avisar("Senha cadastrada!")
        else:
            avisar("Nenhuma senha foi cadastrada")
