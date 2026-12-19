"""Janelas de senha: pedir/cadastrar e alterar."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (JanelaModal, MostrarSenha, criar_botao, criar_label,
                               limitar_caracteres)


class SenhaView(JanelaModal):
    """Pede uma senha. Use pedir() para abrir e receber o que foi digitado."""

    def __init__(self, master, titulo, texto, texto_botao):
        super().__init__(master, titulo, "450x225")
        self._senha = None

        criar_label(self, texto, 14).place(relx=0.5, rely=0.1, anchor="center")
        self.entry_senha = tk.Entry(self, show="*", font=("verdana", 12))
        self.entry_senha.place(relx=0.5, rely=0.35, width=360, anchor="center")
        MostrarSenha(self, self.entry_senha).place(relx=0.5, rely=0.52, anchor="center")
        criar_botao(self, texto_botao, self._confirmar).place(relx=0.5, rely=0.80, anchor="center")

    def _confirmar(self):
        self._senha = self.entry_senha.get()
        self.destroy()

    def pedir(self):
        """Espera a janela fechar. Retorna None se ela for fechada sem confirmar."""
        self.wait_window()
        return self._senha


class AlterarSenhaView(JanelaModal):
    def __init__(self, master, ao_confirmar):
        super().__init__(master, "Alteração de Senha de Administrador", "450x225")
        self._ao_confirmar = ao_confirmar

        criar_label(self, "Senha atual:", 14).place(relx=0.05, rely=0.06)
        self.entry_atual = tk.Entry(self, show="*", font=("verdana", 12))
        self.entry_atual.place(relx=0.5, rely=0.25, width=360, anchor="center")

        criar_label(self, "Nova senha:", 14).place(relx=0.05, rely=0.36)
        self.entry_nova = tk.Entry(self, show="*", font=("verdana", 12))
        self.entry_nova.place(relx=0.5, rely=0.55, width=360, anchor="center")

        MostrarSenha(self, self.entry_atual, self.entry_nova).place(relx=0.5, rely=0.7, anchor="center")
        criar_botao(self, "Alterar Senha", self._confirmar).place(relx=0.5, rely=0.89, anchor="center")

    def _confirmar(self):
        self._ao_confirmar(self.entry_atual.get(), self.entry_nova.get())


class MinhaSenhaView(JanelaModal):
    """Janela em que o colaborador altera a própria senha."""

    def __init__(self, master, colaboradores, ao_confirmar):
        super().__init__(master, "Alterar Minha Senha", "450x380")
        self._ao_confirmar = ao_confirmar

        criar_label(self, "Colaborador:", 12).place(relx=0.1, rely=0.04)
        self.cb_colaborador = ttk.Combobox(self, values=colaboradores, font=("verdana", 12),
                                           state="readonly")
        self.cb_colaborador.place(relx=0.5, rely=0.15, width=360, anchor="center")

        self.entry_atual = self._criar_campo("Senha atual:", 0.22)
        self.entry_nova = self._criar_campo("Nova senha:", 0.40)
        self.entry_repetida = self._criar_campo("Repita a nova senha:", 0.58)

        MostrarSenha(self, self.entry_atual, self.entry_nova, self.entry_repetida).place(
            relx=0.5, rely=0.80, anchor="center")
        criar_botao(self, "Alterar Senha", self._confirmar).place(relx=0.5, rely=0.91, anchor="center")

    def _criar_campo(self, texto, y):
        criar_label(self, texto, 12).place(relx=0.1, rely=y)
        entry = tk.Entry(self, show="*", font=("verdana", 12))
        limitar_caracteres(entry, 20)
        entry.place(relx=0.5, rely=y + 0.11, width=360, anchor="center")
        return entry

    def _confirmar(self):
        self._ao_confirmar(self, self.cb_colaborador.get(), self.entry_atual.get(),
                           self.entry_nova.get(), self.entry_repetida.get())
