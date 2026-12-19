"""Janela de gerenciamento dos feriados."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (AZUL_MEDIO, CampoFormatado, JanelaModal, criar_botao, criar_label,
                               fonte, limitar_caracteres, preencher)


class FeriadosView(JanelaModal):
    def __init__(self, master, controller, ano):
        super().__init__(master, "Gerenciar Feriados", "560x560+100+100")
        self.controller = controller
        self._criar_formulario()
        self._criar_lista(ano)

    def _criar_formulario(self):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.38)

        criar_label(frame, "Gerenciamento de Feriados", 16).place(relx=0.5, rely=0.11, anchor="center")
        criar_label(frame, "Vale para todos os colaboradores", 9, negrito=False).place(
            relx=0.5, rely=0.25, anchor="center")

        criar_label(frame, "Data", 10, negrito=False).place(relx=0.05, rely=0.33)
        self.entry_data = CampoFormatado(frame, font=("verdana", 10))
        self.entry_data.place(relx=0.05, rely=0.44, relwidth=0.2)

        criar_label(frame, "Nome", 10, negrito=False).place(relx=0.29, rely=0.33)
        self.entry_nome = tk.Entry(frame, font=("verdana", 10))
        limitar_caracteres(self.entry_nome, 40)
        self.entry_nome.place(relx=0.29, rely=0.44, relwidth=0.66)

        self._anual = tk.BooleanVar(self, False)
        tk.Checkbutton(frame, text="Repetir todo ano neste mesmo dia", variable=self._anual,
                       bg=AZUL_MEDIO, fg="white", activebackground=AZUL_MEDIO,
                       activeforeground="white", selectcolor=AZUL_MEDIO,
                       font=fonte(10, negrito=False)).place(relx=0.04, rely=0.58)

        criar_botao(frame, "Adicionar", self.controller.adicionar).place(
            relx=0.05, rely=0.77, relwidth=0.24, relheight=0.17)
        criar_botao(frame, "Adicionar nacionais", self.controller.adicionar_nacionais).place(
            relx=0.32, rely=0.77, relwidth=0.38, relheight=0.17)
        criar_botao(frame, "Excluir", self.controller.excluir).place(
            relx=0.73, rely=0.77, relwidth=0.22, relheight=0.17)

    def _criar_lista(self, ano):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.42, relwidth=0.96, relheight=0.56)

        criar_label(frame, "Ano:", 12).place(relx=0.05, rely=0.03)
        self.entry_ano = tk.Entry(frame, font=("verdana", 12))
        limitar_caracteres(self.entry_ano, 4, apenas_digitos=True)
        self.mostrar_ano(ano)
        self.entry_ano.place(relx=0.16, rely=0.03, relwidth=0.12)
        criar_botao(frame, "Ver", self.controller.atualizar, 10).place(
            relx=0.31, rely=0.02, relwidth=0.12)

        colunas = (("data", "Data", 90), ("nome", "Nome", 280), ("repete", "Repete", 90))
        self.tabela = ttk.Treeview(frame, columns=[coluna for coluna, *_ in colunas],
                                   show="headings", selectmode="browse")
        for coluna, texto, largura in colunas:
            self.tabela.heading(coluna, text=texto)
            self.tabela.column(coluna, width=largura)
        self.tabela.place(relx=0.01, rely=0.15, relwidth=0.94, relheight=0.82)

        barra = ttk.Scrollbar(frame, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=barra.set)
        barra.place(relx=0.955, rely=0.15, relwidth=0.035, relheight=0.82)

    def mostrar_ano(self, ano):
        preencher(self.entry_ano, str(ano))

    def mostrar(self, feriados):
        """Recebe [(código, data, nome, repete)], com todos os textos já formatados."""
        self.tabela.delete(*self.tabela.get_children())
        for codigo, *linha in feriados:
            self.tabela.insert("", tk.END, iid=str(codigo), values=linha)

    def obter_dados(self):
        """Retorna (data, nome, repetir todo ano)."""
        return self.entry_data.get(), self.entry_nome.get().strip(), self._anual.get()

    def obter_ano(self):
        return self.entry_ano.get()

    def obter_selecionado(self):
        """Retorna o código do feriado selecionado, ou None."""
        selecao = self.tabela.selection()
        return int(selecao[0]) if selecao else None

    def limpar(self):
        self.entry_data.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self._anual.set(False)
