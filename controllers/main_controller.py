"""Controller da janela principal. Cria os models e abre as outras janelas."""
import config
from controllers.colaboradores_controller import ColaboradoresController
from controllers.planilha_controller import PlanilhaController
from controllers.pontos_controller import PontosController
from controllers.senha_controller import SenhaController
from models.colaborador import ColaboradorModel
from models.planilha import PlanilhaModel
from models.ponto import PontoModel
from models.senha import SenhaModel
from views.componentes import avisar
from views.main_view import MainView

# A posição de cada texto é o tipo gravado no banco de dados
TURNOS = ("Inicio de Turno", "Saida para Almoço", "Retorno do Almoço", "Fim de turno")
ERRO_GRAVACAO = "Erro na Gravação de Pontos"


class MainController:
    def __init__(self):
        self.colaboradores = ColaboradorModel()
        self.pontos = PontoModel()
        self.planilhas = PlanilhaModel(self.colaboradores, self.pontos)
        self.senha = SenhaController(SenhaModel())

        self.view = MainView(self, TURNOS, config.ICONE_USUARIO)
        self.atualizar_colaboradores()

    def iniciar(self):
        self.view.mainloop()

    def atualizar_colaboradores(self):
        self.view.mostrar_colaboradores(self.colaboradores.listar_nomes())

    def registrar_ponto(self):
        nome, turno, senha = self.view.obter_dados()
        registrados = self.pontos.tipos_registrados_hoje(nome)

        if turno in registrados:
            avisar("Ponto já gravado", ERRO_GRAVACAO)
            return
        # turno é -1 quando nada foi selecionado
        if turno < 0 or not registrados.issuperset(range(turno)):
            avisar("Verifique o turno", ERRO_GRAVACAO)
            return

        senha_correta = self.colaboradores.obter_senha(nome)
        if not senha_correta:
            avisar("Colaborador não encontrado", ERRO_GRAVACAO)
        elif senha != senha_correta:
            avisar("Senha inválida", ERRO_GRAVACAO)
        else:
            self.pontos.registrar_agora(nome, turno)
            avisar("Ponto adicionado!")
            self.view.limpar()

    def abrir_colaboradores(self):
        ColaboradoresController(self.view, self.colaboradores, self.senha,
                                ao_alterar=self.atualizar_colaboradores)

    def abrir_pontos(self):
        PontosController(self.view, self.pontos, self.colaboradores, self.planilhas, self.senha)

    def abrir_planilhas(self):
        if self.senha.autorizar(self.view):
            PlanilhaController(self.view, self.planilhas)

    def alterar_senha(self):
        self.senha.alterar(self.view)
