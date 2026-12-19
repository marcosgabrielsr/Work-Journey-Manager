"""Janelas de senha: pedir/cadastrar e alterar."""
import tkinter as tk

from views.componentes import JanelaModal, MostrarSenha, criar_botao, criar_label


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
        super().__init__(master, "Alteração de Senha", "450x225")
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
