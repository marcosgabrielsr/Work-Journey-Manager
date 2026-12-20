"""Cores, widgets e janelas reaproveitados por todas as views."""
import tkinter as tk
from tkinter import messagebox

AZUL_ESCURO = "#043F7C"
AZUL_MEDIO = "#205D9C"
AZUL_CLARO = "#6095C9"


def avisar(mensagem, titulo="Aviso"):
    messagebox.showinfo(titulo, mensagem)


def perguntar(mensagem, titulo="Confirmação"):
    """Pergunta de sim ou não. Retorna True para sim."""
    return messagebox.askyesno(titulo, mensagem)


def perguntar_ou_cancelar(mensagem, titulo="Confirmação"):
    """Retorna True para sim, False para não e None para cancelar."""
    return messagebox.askyesnocancel(titulo, mensagem)


def resumir(linhas, maximo=10):
    """Junta as linhas de uma mensagem, sem deixá-la maior que a tela."""
    if len(linhas) > maximo:
        linhas = [*linhas[:maximo], f"... e mais {len(linhas) - maximo}"]
    return "\n".join(linhas)


def fonte(tamanho, negrito=True):
    return ("verdana", tamanho, "bold" if negrito else "normal")


def criar_label(master, texto, tamanho, negrito=True):
    """Label branca com a mesma cor de fundo do elemento em que está."""
    return tk.Label(master, text=texto, bg=master["bg"], fg="white", font=fonte(tamanho, negrito))


def criar_botao(master, texto, comando, tamanho=12):
    return tk.Button(master, text=texto, bd=2, bg=AZUL_CLARO, fg="white",
                     font=fonte(tamanho), command=comando)


def preencher(entry, valor):
    """Substitui o conteúdo de uma caixa de texto."""
    entry.delete(0, tk.END)
    entry.insert(0, valor)


def limitar_caracteres(entry, maximo, apenas_digitos=False):
    """Impede que a caixa de texto passe do número máximo de caracteres."""
    def validar(valor):
        return len(valor) <= maximo and (not apenas_digitos or valor == "" or valor.isdigit())

    entry.config(validate="key", validatecommand=(entry.register(validar), "%P"))


class JanelaModal(tk.Toplevel):
    """Janela secundária que bloqueia a janela de origem enquanto está aberta."""

    def __init__(self, master, titulo, geometria):
        super().__init__(master, bg=AZUL_ESCURO)
        self.title(titulo)
        self.geometry(geometria)
        self.resizable(False, False)
        self.transient(master)
        self.focus_force()
        # No Linux, o grab_set falha se a janela ainda não estiver visível
        self.wait_visibility()
        self.grab_set()


class MostrarSenha(tk.Checkbutton):
    """Checkbutton que exibe ou oculta o texto das caixas de senha informadas."""

    def __init__(self, master, *entries):
        self._entries = entries
        self._marcado = tk.IntVar(master)
        super().__init__(master, text="Mostrar senha", bg=AZUL_ESCURO, fg="white",
                         activebackground=AZUL_ESCURO, activeforeground="white",
                         selectcolor=AZUL_ESCURO, font=fonte(10, negrito=False),
                         variable=self._marcado, command=self._alternar)

    def _alternar(self):
        for entry in self._entries:
            entry.config(show="" if self._marcado.get() else "*")


def formatar_data(texto):
    """Aplica a máscara DD/MM/AAAA conforme o usuário digita."""
    digitos = "".join(filter(str.isdigit, texto))[:8]
    partes = [digitos[:2], digitos[2:4], digitos[4:]]
    return "/".join(parte for parte in partes if parte)


def formatar_data_ou_mes(texto):
    """Igual a formatar_data, mas também aceita */MM/AAAA (o mês inteiro)."""
    permitido = "".join(c for c in texto if c.isdigit() or c == "*")
    if not permitido.startswith("*"):
        return formatar_data(permitido)

    digitos = "".join(filter(str.isdigit, permitido))[:6]
    if len(digitos) > 2:
        return f"*/{digitos[:2]}/{digitos[2:]}"
    return f"*/{digitos}"


def formatar_horario(texto):
    """Aplica a máscara HH:MM conforme o usuário digita."""
    digitos = "".join(filter(str.isdigit, texto))[:4]
    return f"{digitos[:2]}:{digitos[2:]}" if len(digitos) > 2 else digitos


def _contar_separadores(texto):
    return texto.count("/") + texto.count(":")


class CampoFormatado(tk.Entry):
    """Caixa de texto que insere os separadores da data ou do horário automaticamente."""

    def __init__(self, master, formatador=formatar_data, **opcoes):
        self._formatador = formatador
        self._texto = tk.StringVar(master)
        super().__init__(master, textvariable=self._texto, **opcoes)
        self._texto.trace_add("write", self._ao_digitar)

    def ao_mudar(self, funcao):
        """Chama a função sempre que o texto mudar, já formatado."""
        self._texto.trace_add("write", lambda *_: funcao())

    def _ao_digitar(self, *_):
        cursor = self.index(tk.INSERT)
        original = self._texto.get()
        novo = self._formatador(original)
        if novo == original:
            return

        self._texto.set(novo)

        # Corrige o cursor de acordo com os separadores que entraram ou saíram antes dele
        diferenca = _contar_separadores(novo[:cursor]) - _contar_separadores(original[:cursor])
        posicao = max(0, min(len(novo), cursor + diferenca))
        # Espera a interface atualizar o texto antes de mover o cursor
        self.after_idle(self.icursor, posicao)
