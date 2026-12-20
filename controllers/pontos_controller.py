"""Controller da janela de pontos."""
import sqlite3

from controllers.validacao import ler_data
from models.ponto import ORIGEM_ADMIN, ORIGEM_AUTOMATICA, ORIGEM_MANUAL, normalizar_horario
from views.componentes import avisar, formatar_horario, perguntar, resumir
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
    def __init__(self, master, pontos, colaboradores, planilhas, faltas, senha):
        self.model = pontos
        self.senha = senha
        self.view = PontosView(master, self, colaboradores.listar_nomes(), MOMENTOS)
        self.planilhas = planilhas
        self.faltas = faltas
        self._mostrar(self.model.buscar())

    def _mostrar(self, pontos):
        linhas = [(cod, nome, self._exibir_horario(horario), data, tipo, ORIGENS.get(origem, ""),
                   registrado_em or "")
                  for cod, nome, horario, data, tipo, origem, registrado_em in pontos]
        self.view.mostrar(linhas, destaque=ORIGENS[ORIGEM_MANUAL])

    @staticmethod
    def _exibir_horario(horario):
        """Mostra HHMM como HH:MM. Horários inválidos aparecem como foram gravados."""
        normalizado = normalizar_horario(horario)
        return formatar_horario(normalizado) if normalizado else horario

    def _atualizar(self):
        self.view.limpar()
        self._mostrar(self.model.buscar())

    def _ler_dados(self):
        """Retorna (nome, horário, data, tipo), ou avisa o que falta e retorna None."""
        nome, texto_horario, texto_data, tipo = self.view.obter_dados()
        horario, data = normalizar_horario(texto_horario), ler_data(texto_data)
        if not nome:
            avisar("Selecione o colaborador")
        elif horario is None:
            avisar("Digite um horário válido, no formato HH:MM")
        elif data is None:
            avisar("Digite uma data válida, no formato DD/MM/AAAA")
        elif tipo < 0:
            avisar("Selecione o momento")
        else:
            return nome, horario, data.strftime("%d/%m/%Y"), tipo
        return None

    def _ler_codigo(self):
        """Retorna o código do ponto escolhido, ou avisa e retorna None se ele não existir."""
        codigo = self.view.obter_codigo()
        if not self.model.existe(codigo):
            avisar("Selecione um ponto na lista com um duplo clique")
            return None
        return codigo

    def adicionar(self):
        if not self.senha.autorizar(self.view):
            return
        dados = self._ler_dados()
        if dados:
            self.model.adicionar(*dados, ORIGEM_ADMIN)
            self._atualizar()
            avisar("Pontos adicionados")

    def alterar(self):
        codigo = self._ler_codigo()
        if codigo is None or not self.senha.autorizar(self.view):
            return
        dados = self._ler_dados()
        if dados:
            self.model.alterar(codigo, *dados, ORIGEM_ADMIN)
            self._atualizar()
            avisar("Alteração realizada")

    def excluir(self):
        codigo = self._ler_codigo()
        if codigo is None or not self.senha.autorizar(self.view):
            return
        self.model.excluir(codigo)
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
        meses = self.model.contar_fora_do_mes_atual()
        if not meses:
            avisar("Não há dados antigos para remover")
            return

        linhas = []
        for texto, quantidade in meses:
            mes, ano = map(int, texto.split("/"))
            faltando = self.planilhas.sem_planilha(mes, ano)
            alerta = f" - SEM PLANILHA: {', '.join(faltando)}" if faltando else ""
            linhas.append(f"{texto}: {quantidade} ponto(s){alerta}")
        total = sum(quantidade for _, quantidade in meses)
        # Os meses mais recentes vêm primeiro, pois são os que mais importam conferir
        if not perguntar(f"Serão apagados {total} pontos que não são do mês atual:\n\n"
                         f"{resumir(linhas[::-1])}\n\n"
                         "Um backup será feito antes. Deseja continuar?"):
            return
        if not self.senha.autorizar(self.view):
            return

        try:
            backup = self.model.remover_fora_do_mes_atual()
        except (OSError, sqlite3.Error) as erro:
            avisar(f"Não foi possível fazer o backup, e nada foi apagado.\n\n{erro}")
            return
        self._atualizar()
        avisar(f"Dados Removidos\n\nBackup: {backup.parent.name}/{backup.name}")

    def abrir_atestado(self):
        self.faltas.abrir_atestado(self.view)

    def abrir_adicionar_falta(self):
        self.faltas.abrir_adicionar(self.view)

    def abrir_remover_faltas(self):
        self.faltas.abrir_remover(self.view)
