"""Janela com colaborador e data, usada para atestados e para adicionar/remover faltas."""
from tkinter import ttk

from views.componentes import CampoFormatado, JanelaModal, criar_botao, criar_label, formatar_data


class FaltasView(JanelaModal):
    def __init__(self, master, titulo, texto_botao, colaboradores, ao_confirmar,
                 formatador=formatar_data):
        super().__init__(master, titulo, "450x225")
        self._ao_confirmar = ao_confirmar

        criar_label(self, "Colaborador:", 14).place(relx=0.05, rely=0.06)
        self.cb_colaborador = ttk.Combobox(self, values=colaboradores, font=("verdana", 12),
                                           state="readonly")
        self.cb_colaborador.place(relx=0.5, rely=0.25, width=360, anchor="center")

        criar_label(self, "Data:", 14).place(relx=0.05, rely=0.36)
        self.entry_data = CampoFormatado(self, formatador, font=("verdana", 12))
        self.entry_data.place(relx=0.5, rely=0.55, width=360, anchor="center")

        criar_botao(self, texto_botao, self._confirmar).place(relx=0.5, rely=0.89, anchor="center")

    def _confirmar(self):
        self._ao_confirmar(self, self.cb_colaborador.get(), self.entry_data.get())
