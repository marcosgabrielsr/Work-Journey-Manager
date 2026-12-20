"""Controller da janela principal. Cria os models e abre as outras janelas."""
from datetime import datetime

import config
from controllers.colaboradores_controller import ColaboradoresController
from controllers.erros import tratar_erro
from controllers.faltas_controller import FaltasController
from controllers.feriados_controller import FeriadosController
from controllers.planilha_controller import PlanilhaController
from controllers.pontos_controller import PontosController
from controllers.senha_controller import SenhaController
from models.colaborador import ColaboradorModel
from models.feriado import FeriadoModel
from models.ocorrencia import OcorrenciaModel
from models.planilha import PlanilhaModel
from models.ponto import PontoModel, normalizar_horario
from models.senha import SenhaModel
from views.componentes import avisar
from views.main_view import MainView
from views.senha_view import MinhaSenhaView

# A posição de cada texto é o tipo gravado no banco de dados
TURNOS = ("Inicio de Turno", "Saida para Almoço", "Retorno do Almoço", "Fim de turno")
ERRO_GRAVACAO = "Erro na Gravação de Pontos"


class MainController:
    def __init__(self):
        self.colaboradores = ColaboradorModel()
        self.pontos = PontoModel()
        self.ocorrencias = OcorrenciaModel()
        self.feriados = FeriadoModel()
        self.planilhas = PlanilhaModel(self.colaboradores, self.pontos,
                                       self.ocorrencias, self.feriados)
        self.senha = SenhaController(SenhaModel())

        self.view = MainView(self, TURNOS, config.ICONE_USUARIO)
        # O tkinter chama este método quando um clique ou evento causa um erro
        self.view.report_callback_exception = tratar_erro
        self.atualizar_colaboradores()

    def iniciar(self):
        self.view.mainloop()

    def atualizar_colaboradores(self):
        self.view.mostrar_colaboradores(self.colaboradores.listar_nomes())

    def registrar_ponto(self):
        nome, turno, horario, senha = self.view.obter_dados()
        registrados = self.pontos.registrados_hoje(nome)

        if turno in registrados:
            avisar("Ponto já gravado", ERRO_GRAVACAO)
            return
        # turno é -1 quando nada foi selecionado
        if turno < 0 or not registrados.keys() >= set(range(turno)):
            avisar("Verifique o turno", ERRO_GRAVACAO)
            return
        if horario is not None:
            erro = self._validar_horario(horario, turno, registrados)
            if erro:
                avisar(erro, ERRO_GRAVACAO)
                return
            horario = normalizar_horario(horario)

        if self.colaboradores.obter_codigo(nome) is None:
            avisar("Colaborador não encontrado", ERRO_GRAVACAO)
        elif not self.colaboradores.tem_senha(nome):
            avisar("Colaborador sem senha. Peça ao administrador para cadastrar uma", ERRO_GRAVACAO)
        elif not self.colaboradores.verificar_senha(nome, senha):
            avisar("Senha inválida", ERRO_GRAVACAO)
        else:
            self.pontos.registrar_hoje(nome, turno, horario)
            avisar("Ponto adicionado!")
            self.view.limpar()

    @staticmethod
    def _validar_horario(horario, turno, registrados):
        """Retorna a mensagem de erro do horário digitado (HH:MM), ou None se for válido."""
        digitado = normalizar_horario(horario)
        if digitado is None:
            return "Digite um horário válido, no formato HH:MM"
        if digitado > datetime.now().strftime("%H%M"):
            return "O horário não pode ser maior que o atual"
        if turno > 0 and digitado < (normalizar_horario(registrados[turno - 1]) or ""):
            return "O horário não pode ser menor que o do momento anterior"
        return None

    def abrir_colaboradores(self):
        if not self.senha.autorizar(self.view):
            return
        ColaboradoresController(self.view, self.colaboradores, self.pontos, self.ocorrencias,
                                self.planilhas, self.senha,
                                ao_alterar=self.atualizar_colaboradores)

    def abrir_pontos(self):
        if not self.senha.autorizar(self.view):
            return
        faltas = FaltasController(self.colaboradores, self.ocorrencias, self.feriados,
                                  self.planilhas, self.senha)
        PontosController(self.view, self.pontos, self.colaboradores, self.planilhas, faltas,
                         self.senha)

    def abrir_feriados(self):
        FeriadosController(self.view, self.feriados, self.planilhas, self.senha)

    def abrir_planilhas(self):
        if self.senha.autorizar(self.view):
            PlanilhaController(self.view, self.planilhas, self.feriados, self.ocorrencias,
                               self.colaboradores, self.pontos)

    def alterar_senha(self):
        self.senha.alterar(self.view)

    def alterar_minha_senha(self):
        MinhaSenhaView(self.view, self.colaboradores.listar_nomes(), self._gravar_minha_senha)

    def _gravar_minha_senha(self, janela, nome, atual, nova, repetida):
        if not nome or not nova:
            avisar("Preencha todos os campos!")
        elif not self.colaboradores.verificar_senha(nome, atual):
            avisar("Senha atual inválida")
        elif nova != repetida:
            avisar("As novas senhas não são iguais")
        else:
            self.colaboradores.definir_senha(self.colaboradores.obter_codigo(nome), nova)
            janela.destroy()
            avisar("Senha alterada!")
