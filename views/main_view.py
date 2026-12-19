"""Janela principal, onde os colaboradores registram o ponto."""
import tkinter as tk
from tkinter import ttk

from views.componentes import (AZUL_ESCURO, AZUL_MEDIO, CampoFormatado, criar_botao, criar_label,
                               fonte, formatar_horario, limitar_caracteres)


class MainView(tk.Tk):
    def __init__(self, controller, turnos, icone):
        super().__init__()
        self.controller = controller
        self.title("Sistema de Pontos")
        self.configure(bg=AZUL_ESCURO)
        self.geometry("650x500+650+300")

        self._criar_formulario(turnos, icone)
        self._criar_botoes()
        self._criar_menu()

    def _criar_menu(self):
        barra = tk.Menu(self)
        self.config(menu=barra)
        gerenciamento = tk.Menu(barra, tearoff=0)
        utilitarios = tk.Menu(barra, tearoff=0)
        sobre = tk.Menu(barra, tearoff=0)
        barra.add_cascade(label="Gerenciamento", menu=gerenciamento)
        barra.add_cascade(label="Utilitários", menu=utilitarios)
        barra.add_cascade(label="Sobre", menu=sobre)

        gerenciamento.add_command(label="Gerenciar Colaboradores", command=self.controller.abrir_colaboradores)
        gerenciamento.add_command(label="Gerenciar Dados", command=self.controller.abrir_pontos)
        gerenciamento.add_command(label="Gerenciar Feriados", command=self.controller.abrir_feriados)
        gerenciamento.add_command(label="Gerar Planilha", command=self.controller.abrir_planilhas)
        gerenciamento.add_command(label="Alterar Senha de Administrador",
                                  command=self.controller.alterar_senha)

        utilitarios.add_command(label="Alterar Minha Senha",
                                command=self.controller.alterar_minha_senha)

    def _criar_formulario(self, turnos, icone):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.76)

        criar_label(frame, "Sistema de Pontos", 20).place(relx=0.5, rely=0.05, anchor="center")

        # A imagem precisa ficar em um atributo para não ser descartada pelo Python
        self._icone = tk.PhotoImage(master=self, file=str(icone))
        tk.Label(self, image=self._icone, bg=AZUL_MEDIO).place(relx=0.5, rely=0.25, anchor="center")

        criar_label(frame, "Colaborador:", 14).place(relx=0.05, rely=0.50)
        self.cb_colaborador = ttk.Combobox(frame, font=("verdana", 14), state="readonly")
        self.cb_colaborador.place(relx=0.35, rely=0.50, relwidth=0.60)

        criar_label(frame, "Momento:", 14).place(relx=0.05, rely=0.63)
        self.cb_turno = ttk.Combobox(frame, values=turnos, font=("verdana", 14), state="readonly")
        self.cb_turno.place(relx=0.35, rely=0.63, relwidth=0.60)

        criar_label(frame, "Horário:", 14).place(relx=0.05, rely=0.76)
        self.entry_horario = CampoFormatado(frame, formatar_horario, font=fonte(14, negrito=False),
                                            state="disabled")
        self.entry_horario.place(relx=0.35, rely=0.76, relwidth=0.15)

        self._horario_manual = tk.BooleanVar(self, False)
        tk.Checkbutton(frame, text="Digitar o horário", variable=self._horario_manual,
                       command=self._alternar_horario, bg=AZUL_MEDIO, fg="white",
                       activebackground=AZUL_MEDIO, activeforeground="white",
                       selectcolor=AZUL_MEDIO, font=fonte(11, negrito=False)).place(
            relx=0.53, rely=0.76)

        criar_label(frame, "Senha:", 14).place(relx=0.05, rely=0.89)
        self.entry_senha = tk.Entry(frame, show="*", font=fonte(14, negrito=False))
        limitar_caracteres(self.entry_senha, 20)
        self.entry_senha.place(relx=0.35, rely=0.89, relwidth=0.6)

    def _criar_botoes(self):
        frame = tk.Frame(self, bg=AZUL_MEDIO)
        frame.place(relx=0.02, rely=0.80, relwidth=0.96, relheight=0.18)

        criar_botao(frame, "Gravar", self.controller.registrar_ponto, 14).place(
            relx=0.15, rely=0.32, relwidth=0.2, relheight=0.4)
        criar_botao(frame, "Limpar", self.limpar, 14).place(
            relx=0.65, rely=0.32, relwidth=0.2, relheight=0.4)

    def _alternar_horario(self):
        if self._horario_manual.get():
            self.entry_horario.config(state="normal")
            self.entry_horario.focus_set()
        else:
            self.entry_horario.delete(0, tk.END)
            self.entry_horario.config(state="disabled")

    def mostrar_colaboradores(self, nomes):
        self.cb_colaborador.config(values=nomes)

    def obter_dados(self):
        """Retorna (nome, posição do turno ou -1, horário digitado ou None, senha)."""
        horario = self.entry_horario.get() if self._horario_manual.get() else None
        return self.cb_colaborador.get(), self.cb_turno.current(), horario, self.entry_senha.get()

    def limpar(self):
        self.cb_colaborador.set("")
        self.cb_turno.set("")
        self.entry_senha.delete(0, tk.END)
        self._horario_manual.set(False)
        self._alternar_horario()
