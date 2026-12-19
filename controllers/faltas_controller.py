"""Controller das janelas de atestado e de adicionar/remover faltas."""
from datetime import datetime

from controllers.feriados_controller import aviso_de_falhas
from models import ocorrencia as oc
from models.planilha import ATESTADO, DOMINGO, FALTA, FERIADO
from views.componentes import avisar, formatar_data_ou_mes
from views.faltas_view import FaltasView


class FaltasController:
    def __init__(self, colaboradores, ocorrencias, feriados, planilhas, senha):
        self.colaboradores = colaboradores
        self.ocorrencias = ocorrencias
        self.feriados = feriados
        self.planilhas = planilhas
        self.senha = senha

    def abrir_atestado(self, master):
        self._abrir(master, "Adicionar atestado", "Adicionar atestado", self.adicionar_atestado)

    def abrir_adicionar(self, master):
        self._abrir(master, "Adicionar Faltas Funcionário", "Adicionar faltas",
                    self.adicionar_falta)

    def abrir_remover(self, master):
        self._abrir(master, "Remover Faltas Funcionário", "Remover faltas",
                    self.remover_faltas, formatador=formatar_data_ou_mes)

    def _abrir(self, master, titulo, botao, ao_confirmar, **opcoes):
        FaltasView(master, titulo, botao, self.colaboradores.listar_nomes(),
                   ao_confirmar, **opcoes)

    @staticmethod
    def _ler_data(nome, texto):
        """Converte a data digitada, ou avisa e retorna None se algo estiver errado."""
        try:
            data = datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            data = None
        if not nome or data is None:
            avisar("Selecione o colaborador e informe uma data válida")
            return None
        return data

    def _gravar(self, view, nome, datas, tipo, mensagem):
        """Pede a senha, grava as ocorrências e atualiza a planilha, se ela existir."""
        if not self.senha.autorizar(view):
            return
        cod = self.colaboradores.obter_codigo(nome)
        for data in datas:
            self.ocorrencias.definir(cod, data, tipo)
        falhas = self.planilhas.atualizar_dias(datas, [nome])
        view.destroy()
        avisar(mensagem + aviso_de_falhas(falhas))

    def _situacoes(self, nome, data):
        return self.planilhas.situacoes_do_mes(nome, data.month, data.year)

    def adicionar_atestado(self, view, nome, texto_data):
        data = self._ler_data(nome, texto_data)
        if data is None:
            return

        situacao, tem_pontos = self._situacoes(nome, data)[data]
        if situacao == ATESTADO:
            avisar("Atestado já adicionado")
        elif situacao == FERIADO:
            avisar("Este dia é feriado")
        elif situacao != FALTA and (tem_pontos or data.weekday() == DOMINGO):
            avisar("Não houve falta neste dia")
        else:
            # Inclui dias futuros, já que o atestado pode cobrir vários dias
            self._gravar(view, nome, [data], oc.ATESTADO, "Atestado adicionado")

    def adicionar_falta(self, view, nome, texto_data):
        data = self._ler_data(nome, texto_data)
        if data is None:
            return
        if self.feriados.em(data):
            avisar("Este dia é feriado")
            return
        self._gravar(view, nome, [data], oc.FALTA, "Falta Adicionada")

    def remover_faltas(self, view, nome, texto_data):
        mes_inteiro = texto_data.startswith("*")
        data = self._ler_data(nome, texto_data.replace("*", "01"))
        if data is None:
            return

        situacoes = self._situacoes(nome, data)
        if mes_inteiro:
            # Os atestados são mantidos
            datas = [dia for dia, (situacao, _) in situacoes.items() if situacao == FALTA]
        else:
            datas = [data] if situacoes[data][0] in (FALTA, ATESTADO) else []

        if not datas:
            avisar("Não há faltas neste mês" if mes_inteiro else "Não houve falta neste dia")
            return
        self._gravar(view, nome, datas, oc.ABONO, "Falta(s) removida(s)")
