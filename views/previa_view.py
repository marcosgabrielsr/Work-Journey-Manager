"""Janela de pré-visualização e edição dos horários que vão para as planilhas."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (AZUL_ESCURO, AZUL_MEDIO, CampoFormatado, JanelaModal, criar_botao,
                               criar_label, fonte, formatar_horario, preencher)

BRANCO = "white"
COR_MANUAL = "#FFE08A"
COR_ALTERADO = "#A8D8FF"
COR_INVALIDO = "#FFB3B3"
CORES_SITUACAO = {"erro": "#FFB3B3", "atencao": "#FFE08A", "feriado": "#B6F2B6", "normal": "white"}

TITULOS = ("Dia", "Semana", "Entrada", "Saída almoço", "Volta almoço", "Fim", "Situação", "")
LARGURAS = (50, 80, 95, 110, 110, 95, 280, 60)
COLUNA_SITUACAO = 6
MAXIMO_DE_DIAS = 31


class PreviaView(JanelaModal):
    def __init__(self, master, controller, titulo, colaboradores):
        super().__init__(master, "Pré-visualização das Planilhas", "940x640+60+20")
        self.controller = controller
        self._celulas = []   # [linha][coluna]
        self._linhas = []    # widgets de cada linha, na ordem das colunas
        self._situacoes = []
        self._botoes = []     # abrem o menu de faltas e atestados de cada dia
        self._total_de_dias = 0
        self._carregando = False

        self._criar_topo(titulo, colaboradores)
        self._criar_rodape()
        self._criar_tabela()
        self.protocol("WM_DELETE_WINDOW", controller.fechar)

    def _criar_topo(self, titulo, colaboradores):
        frame = tk.Frame(self, bg=AZUL_ESCURO)
        frame.pack(side="top", fill="x", padx=12, pady=(10, 4))
        criar_label(frame, titulo, 14).pack(side="left")

        criar_botao(frame, "Próximo >", self.controller.proximo, 10).pack(side="right")
        self.cb_colaborador = ttk.Combobox(frame, values=colaboradores, state="readonly",
                                           font=("verdana", 11), width=28)
        self.cb_colaborador.pack(side="right", padx=6)
        criar_botao(frame, "< Anterior", self.controller.anterior, 10).pack(side="right")

        self.cb_colaborador.bind("<<ComboboxSelected>>", lambda _: self.controller.escolher())
        # Sem isto, rolar o mouse sobre a lista trocaria de colaborador sem querer
        for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.cb_colaborador.bind(evento, lambda _: "break")

        self.lb_aviso = tk.Label(self, bg=AZUL_ESCURO, fg=COR_MANUAL, font=fonte(9))
        self.lb_aviso.pack(side="top", fill="x")

    def _criar_rodape(self):
        frame = tk.Frame(self, bg=AZUL_ESCURO)
        frame.pack(side="bottom", fill="x", padx=12, pady=10)
        for texto, cor in (("Digitado pelo colaborador", COR_MANUAL),
                           ("Alterado, não salvo (*)", COR_ALTERADO), ("Inválido", COR_INVALIDO)):
            tk.Label(frame, text=texto, bg=cor, font=fonte(8, negrito=False), padx=6).pack(
                side="left", padx=(0, 6))

        criar_botao(frame, "Gerar planilhas", self.controller.gerar).pack(side="right")
        self.btn_salvar = criar_botao(frame, "Salvar", self.controller.salvar)
        self.btn_salvar.pack(side="right", padx=8)

    def _criar_tabela(self):
        cabecalho = tk.Frame(self, bg=AZUL_MEDIO)
        cabecalho.pack(side="top", fill="x", padx=12)
        self._definir_larguras(cabecalho)
        for coluna, texto in enumerate(TITULOS):
            titulo = criar_label(cabecalho, texto, 9)
            titulo.grid(row=0, column=coluna, pady=4)
            if coluna == COLUNA_SITUACAO:
                titulo.grid(sticky="w", padx=(8, 0))

        corpo = tk.Frame(self, bg=AZUL_MEDIO)
        corpo.pack(side="top", fill="both", expand=True, padx=12)
        self._canvas = tk.Canvas(corpo, bg=AZUL_MEDIO, highlightthickness=0)
        barra = ttk.Scrollbar(corpo, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self._grade = tk.Frame(self._canvas, bg=AZUL_MEDIO)
        self._definir_larguras(self._grade)
        self._canvas.create_window(0, 0, window=self._grade, anchor="nw")
        self._grade.bind("<Configure>", lambda _: self._canvas.configure(
            scrollregion=self._canvas.bbox("all")))
        for linha in range(MAXIMO_DE_DIAS):
            self._criar_linha(linha)

        self.bind("<MouseWheel>", lambda e: self._rolar(-1 if e.delta > 0 else 1))
        self.bind("<Button-4>", lambda _: self._rolar(-1))
        self.bind("<Button-5>", lambda _: self._rolar(1))

    @staticmethod
    def _definir_larguras(frame):
        for coluna, largura in enumerate(LARGURAS):
            frame.columnconfigure(coluna, minsize=largura)

    def _criar_linha(self, linha):
        dia = criar_label(self._grade, "", 10)
        semana = criar_label(self._grade, "", 10, negrito=False)
        celulas = []
        for coluna in range(4):
            celula = CampoFormatado(self._grade, formatar_horario, width=7, justify="center",
                                    font=("verdana", 10), disabledforeground="#555555")
            celula.ao_mudar(lambda i=linha, c=coluna: self._ao_editar(i, c))
            for tecla, passo in (("<Return>", 1), ("<Down>", 1), ("<Up>", -1)):
                celula.bind(tecla, lambda _, i=linha + passo, c=coluna: self._focar(i, c))
            celula.bind("<FocusIn>", lambda _, i=linha: self._mostrar_linha(i))
            celulas.append(celula)
        situacao = tk.Label(self._grade, bg=AZUL_MEDIO, font=fonte(9, negrito=False), anchor="w")

        botao = criar_botao(self._grade, "Mudar", lambda: self._abrir_opcoes(linha), 8)
        botao.config(pady=0, bd=1, takefocus=0)

        widgets = [dia, semana, *celulas, situacao, botao]
        for coluna, widget in enumerate(widgets):
            widget.grid(row=linha, column=coluna, pady=1)
        situacao.grid(sticky="w", padx=(8, 0))
        self._linhas.append(widgets)
        self._celulas.append(celulas)
        self._situacoes.append(situacao)
        self._botoes.append(botao)

    def _abrir_opcoes(self, linha):
        """Mostra o menu do dia, com as opções [(texto, função)] dadas pelo controller."""
        menu = tk.Menu(self, tearoff=0)
        for texto, funcao in self.controller.opcoes_do_dia(linha):
            menu.add_command(label=texto, command=funcao)
        botao = self._botoes[linha]
        menu.tk_popup(botao.winfo_rootx(), botao.winfo_rooty() + botao.winfo_height())

    # ------------------------------------------------------------- navegação

    def _rolar(self, passo):
        self._canvas.yview_scroll(passo * 2, "units")

    def _focar(self, linha, coluna):
        if 0 <= linha < self._total_de_dias:
            celula = self._celulas[linha][coluna]
            celula.focus_set()
            celula.select_range(0, tk.END)
        return "break"

    def _mostrar_linha(self, linha):
        """Rola a tabela se a linha que recebeu o foco não estiver visível."""
        total = self._grade.winfo_height()
        widget = self._celulas[linha][0]
        topo, base = widget.winfo_y() - 4, widget.winfo_y() + widget.winfo_height() + 4
        visivel = self._canvas.canvasy(0)
        altura = self._canvas.winfo_height()
        if topo < visivel:
            self._canvas.yview_moveto(topo / total)
        elif base > visivel + altura:
            self._canvas.yview_moveto((base - altura) / total)

    def _ao_editar(self, linha, coluna):
        if not self._carregando:
            self.controller.ao_editar(linha, coluna)

    # ----------------------------------------------------------------- dados

    def mostrar(self, nome, dias, editavel, aviso=""):
        """Recebe [(dia, semana, [quatro horários em HH:MM])] do colaborador."""
        self._carregando = True
        self.cb_colaborador.set(nome)
        self.lb_aviso.config(text=aviso)
        self.btn_salvar.config(state="normal" if editavel else "disabled")
        self._total_de_dias = len(dias)
        for linha, widgets in enumerate(self._linhas):
            if linha >= len(dias):
                for widget in widgets:
                    widget.grid_remove()
                continue
            for widget in widgets:
                widget.grid()
            dia, semana, horarios = dias[linha]
            widgets[0].config(text=dia)
            widgets[1].config(text=semana)
            for celula, horario in zip(self._celulas[linha], horarios):
                celula.config(state="normal")
                preencher(celula, horario)
                celula.config(state="normal" if editavel else "disabled")
        self._canvas.yview_moveto(0)
        self._carregando = False

    def pintar_celula(self, linha, coluna, cor):
        self._celulas[linha][coluna].config(bg=cor, disabledbackground=cor)

    def mostrar_situacao(self, linha, texto, tipo):
        """O tipo é uma das chaves de CORES_SITUACAO."""
        self._situacoes[linha].config(text=texto, fg=CORES_SITUACAO[tipo])

    def permitir_mudar(self, linha, permitir):
        """Habilita ou não o menu de faltas e atestados do dia."""
        self._botoes[linha].config(state="normal" if permitir else "disabled")

    def obter_linha(self, linha):
        return [celula.get() for celula in self._celulas[linha]]

    def obter_colaborador(self):
        return self.cb_colaborador.get()

    def focar_celula(self, linha, coluna):
        self._focar(linha, coluna)
