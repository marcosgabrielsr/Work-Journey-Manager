"""Janela de gerenciamento dos colaboradores."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (AZUL_MEDIO, JanelaModal, criar_botao, criar_label,
                               limitar_caracteres, preencher)


class ColaboradoresView(JanelaModal):
    def __init__(self, master, controller):
        super().__init__(master, "Gerenciamento de Colaboradores", "500x600+100+100")
        self.controller = controller
        self._criar_formulario()
        self._criar_tabela()

    def _criar_formulario(self):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.46)

        criar_label(frame, "Gerenciamento de", 16).place(relx=0.25, rely=0.05)
        criar_label(frame, "Colaboradores", 16).place(relx=0.3, rely=0.2)

        criar_label(frame, "Código", 12).place(relx=0.05, rely=0.38)
        self.entry_codigo = tk.Entry(frame)
        self.entry_codigo.place(relx=0.05, rely=0.47, relwidth=0.15)

        criar_label(frame, "Nome", 12).place(relx=0.05, rely=0.59)
        self.entry_nome = tk.Entry(frame)
        self.entry_nome.place(relx=0.05, rely=0.68, relwidth=0.9)

        criar_label(frame, "Senha", 12).place(relx=0.05, rely=0.81)
        criar_label(frame, "(ao alterar, deixe em branco para manter a atual)", 8,
                    negrito=False).place(relx=0.21, rely=0.825)
        self.entry_senha = tk.Entry(frame, show="*")
        limitar_caracteres(self.entry_senha, 20)
        self.entry_senha.place(relx=0.05, rely=0.90, relwidth=0.9)

        botoes = (
            ("Novo", self.controller.adicionar, 0.28),
            ("Alterar", self.controller.alterar, 0.505),
            ("Excluir", self.controller.excluir, 0.73),
        )
        for texto, comando, x in botoes:
            criar_botao(frame, texto, comando).place(relx=x, rely=0.4, relwidth=0.22, relheight=0.16)

    def _criar_tabela(self):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.5, relwidth=0.96, relheight=0.46)

        self.tabela = ttk.Treeview(frame, height=3, columns=("codigo", "nome"))
        self.tabela.column("#0", width=1)
        for coluna, texto, largura in (("codigo", "Codigo", 50), ("nome", "Nome", 200)):
            self.tabela.heading(coluna, text=texto)
            self.tabela.column(coluna, width=largura)
        self.tabela.place(relx=0.01, rely=0.1, relwidth=0.95, relheight=0.85)

        barra = ttk.Scrollbar(frame, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=barra.set)
        barra.place(relx=0.96, rely=0.1, relwidth=0.04, relheight=0.85)
        self.tabela.bind("<Double-1>", self._ao_clicar_duas_vezes)

    def _ao_clicar_duas_vezes(self, _evento):
        self.limpar()
        for item in self.tabela.selection():
            codigo, nome = self.tabela.item(item, "values")
            preencher(self.entry_codigo, codigo)
            preencher(self.entry_nome, nome)

    def mostrar(self, colaboradores):
        self.tabela.delete(*self.tabela.get_children())
        for colaborador in colaboradores:
            self.tabela.insert("", tk.END, values=colaborador)

    def obter_dados(self):
        """Retorna (código, nome, senha)."""
        return self.entry_codigo.get(), self.entry_nome.get(), self.entry_senha.get()

    def limpar(self):
        for entry in (self.entry_codigo, self.entry_nome, self.entry_senha):
            entry.delete(0, tk.END)
