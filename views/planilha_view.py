"""Janela para escolher o mês e o ano das planilhas."""
import tkinter as tk

from views.componentes import JanelaModal, criar_botao, criar_label, limitar_caracteres


class PlanilhaView(JanelaModal):
    def __init__(self, master, ao_confirmar):
        super().__init__(master, "Gerar Planilha", "400x200")
        self._ao_confirmar = ao_confirmar

        criar_label(self, "Gerar Planilha", 16).place(relx=0.28, rely=0.075)

        criar_label(self, "Mês:", 12).place(relx=0.12, rely=0.33)
        self.entry_mes = tk.Entry(self)
        limitar_caracteres(self.entry_mes, 2, apenas_digitos=True)
        self.entry_mes.place(relx=0.25, rely=0.305, relwidth=0.1, relheight=0.15)

        criar_label(self, "Ano:", 12).place(relx=0.51, rely=0.33)
        self.entry_ano = tk.Entry(self)
        limitar_caracteres(self.entry_ano, 4, apenas_digitos=True)
        self.entry_ano.place(relx=0.64, rely=0.305, relwidth=0.25, relheight=0.15)

        criar_botao(self, "Aplicar", self._confirmar).place(relx=0.36, rely=0.73)

    def _confirmar(self):
        self._ao_confirmar(self.entry_mes.get(), self.entry_ano.get())
