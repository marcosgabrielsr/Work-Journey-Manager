"""Janela de gerenciamento dos pontos."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (AZUL_ESCURO, AZUL_MEDIO, CampoFormatado, JanelaModal, criar_botao,
                               criar_label, formatar_horario, preencher)


class PontosView(JanelaModal):
    def __init__(self, master, controller, colaboradores, momentos):
        super().__init__(master, "Gerenciar Pontos", "760x520+100+100")
        self.controller = controller
        self._momentos = momentos
        self._criar_menu()
        self._criar_formulario(colaboradores)
        self._criar_tabela()

    def _criar_menu(self):
        barra = tk.Menu(self)
        self.config(menu=barra)
        avancadas = tk.Menu(barra, tearoff=0)
        remocao = tk.Menu(barra, tearoff=0)

        barra.add_cascade(label="Opções Avançadas", menu=avancadas)
        avancadas.add_cascade(label="Opções de Remoção", menu=remocao)
        avancadas.add_command(label="Adicionar atestado", command=self.controller.abrir_atestado)
        avancadas.add_command(label="Adicionar Falta", command=self.controller.abrir_adicionar_falta)

        remocao.add_command(label="Remover dados antigos", command=self.controller.remover_dados_antigos)
        remocao.add_command(label="Remover faltas", command=self.controller.abrir_remover_faltas)

    def _criar_formulario(self, colaboradores):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.46)
        fonte_campo = ("verdana", 8)

        criar_label(frame, "Gerenciamento de Pontos", 16).place(relx=0.5, rely=0.13, anchor="center")

        criar_label(frame, "Código", 10, negrito=False).place(relx=0.05, rely=0.24)
        self.entry_codigo = tk.Entry(frame, font=fonte_campo)
        self.entry_codigo.place(relx=0.05, rely=0.33, relwidth=0.105)

        criar_label(frame, "Nome", 10, negrito=False).place(relx=0.05, rely=0.47)
        self.cb_nome = ttk.Combobox(frame, values=colaboradores, font=fonte_campo, state="readonly")
        self.cb_nome.place(relx=0.05, rely=0.56, relwidth=0.7)

        criar_label(frame, "Horário", 10, negrito=False).place(relx=0.05, rely=0.70)
        self.entry_horario = CampoFormatado(frame, formatar_horario, font=fonte_campo)
        self.entry_horario.place(relx=0.05, rely=0.79, relwidth=0.15)

        criar_label(frame, "Data", 10, negrito=False).place(relx=0.28, rely=0.70)
        self.entry_data = CampoFormatado(frame, font=fonte_campo)
        self.entry_data.place(relx=0.28, rely=0.79, relwidth=0.15)

        criar_label(frame, "Momento", 10, negrito=False).place(relx=0.51, rely=0.70)
        self.cb_momento = ttk.Combobox(frame, values=self._momentos, font=fonte_campo, state="readonly")
        self.cb_momento.place(relx=0.51, rely=0.79, relwidth=0.24)

        botoes = (
            ("Novo", self.controller.adicionar, 0.2),
            ("Alterar", self.controller.alterar, 0.4),
            ("Excluir", self.controller.excluir, 0.6),
            ("Buscar", self.controller.buscar, 0.8),
        )
        for texto, comando, x in botoes:
            criar_botao(frame, texto, comando, 14).place(
                relx=x, rely=0.315, relwidth=0.15, relheight=0.12)

        self._criar_filtros(frame)

    def _criar_filtros(self, master):
        frame = tk.Frame(master, bg=AZUL_ESCURO)
        frame.place(relx=0.77, rely=0.56, relheight=0.40, relwidth=0.22)
        ttk.Style(self).configure("TCheckbutton", background=AZUL_ESCURO, foreground="white")

        self._filtrar_nome = tk.BooleanVar(self, True)
        self._filtrar_data = tk.BooleanVar(self, False)
        ttk.Checkbutton(frame, text="Nome", takefocus=0, variable=self._filtrar_nome).place(
            relx=0.1, rely=0.1)
        ttk.Checkbutton(frame, text="Data", takefocus=0, variable=self._filtrar_data).place(
            relx=0.1, rely=0.4)

    def _criar_tabela(self):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.5, relwidth=0.96, relheight=0.46)

        colunas = (
            ("codigo", "Codigo", 30),
            ("nome", "Nome", 200),
            ("horario", "Horario", 40),
            ("data", "Data", 60),
            ("momento", "Momento", 30),
            ("origem", "Origem", 80),
            ("registrado_em", "Registrado em", 120),
        )
        self.tabela = ttk.Treeview(frame, height=3, columns=[coluna for coluna, *_ in colunas])
        self.tabela.column("#0", width=1)
        for coluna, texto, largura in colunas:
            self.tabela.heading(coluna, text=texto)
            self.tabela.column(coluna, width=largura)
        self.tabela.place(relx=0.01, rely=0.05, relwidth=0.95, relheight=0.85)

        barra = ttk.Scrollbar(frame, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=barra.set)
        barra.place(relx=0.96, rely=0.05, relwidth=0.028, relheight=0.85)
        self.tabela.tag_configure("destaque", background="#FFE08A", foreground="black")
        self.tabela.bind("<Double-1>", self._ao_clicar_duas_vezes)

    def _ao_clicar_duas_vezes(self, _evento):
        self.limpar()
        for item in self.tabela.selection():
            codigo, nome, horario, data, tipo, *_ = self.tabela.item(item, "values")
            preencher(self.entry_codigo, codigo)
            self.cb_nome.set(nome)
            preencher(self.entry_horario, horario)
            preencher(self.entry_data, data)
            self.cb_momento.current(int(tipo))

    def mostrar(self, pontos, destaque):
        """Preenche a tabela, colorindo os pontos cuja origem é igual a destaque."""
        self.tabela.delete(*self.tabela.get_children())
        for ponto in pontos:
            tags = ("destaque",) if destaque in ponto[5:] else ()
            self.tabela.insert("", tk.END, values=ponto, tags=tags)

    def obter_codigo(self):
        return self.entry_codigo.get()

    def obter_dados(self):
        """Retorna (nome, horário, data, posição do momento ou -1)."""
        return (self.cb_nome.get(), self.entry_horario.get(), self.entry_data.get(),
                self.cb_momento.current())

    def obter_filtros(self):
        """Retorna (nome, data), com None no lugar dos filtros desmarcados."""
        nome = self.cb_nome.get() if self._filtrar_nome.get() else None
        data = self.entry_data.get() if self._filtrar_data.get() else None
        return nome, data

    def limpar(self):
        for entry in (self.entry_codigo, self.entry_data, self.entry_horario):
            entry.delete(0, tk.END)
        self.cb_nome.set("")
        self.cb_momento.set("")
