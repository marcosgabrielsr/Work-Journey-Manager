"""Model das planilhas mensais de ponto (arquivos .xlsx).

As planilhas são um retrato do que está no banco: pontos, faltas, atestados e feriados.
"""
from calendar import monthrange
from copy import copy
from datetime import date, datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import column_index_from_string

import config
from models import ocorrencia as oc

# Cada coluna corresponde a um tipo de ponto (0 a 3)
COLUNAS = ("D", "E", "F", "G")
COL_INICIO = column_index_from_string(COLUNAS[0])
COL_FIM = column_index_from_string(COLUNAS[-1])

# Define a carga horária do dia: o dia da semana (1 a 7) ou "F" para feriado
COLUNA_TIPO_DIA = "A"

# O dia 1 fica na linha 7 da planilha
DESLOCAMENTO_LINHA = 6
DOMINGO = 6

# Situações de um dia
NORMAL = "Normal"
FERIADO = "Feriado"
FALTA = "Falta sem Justificativa"
ATESTADO = "Falta com Atestado"


def _preenchimento(cor):
    return PatternFill(start_color=cor, end_color=cor, fill_type="solid")


ALINHAMENTO_CENTRO = Alignment(horizontal="center", vertical="center")
# Situação: (preenchimento, fonte)
ESTILOS = {
    FALTA: (_preenchimento("FFCCCC"), Font(color="FF0000", bold=True)),
    ATESTADO: (_preenchimento("ADCBFF"), Font(color="0000FF", bold=True)),
    FERIADO: (_preenchimento("CCFFCC"), Font(color="006100", bold=True)),
}


class PlanilhaModel:
    def __init__(self, colaboradores, pontos, ocorrencias, feriados,
                 pasta=config.PASTA_PLANILHAS, modelo=config.MODELO_PLANILHA):
        self.colaboradores = colaboradores
        self.pontos = pontos
        self.ocorrencias = ocorrencias
        self.feriados = feriados
        self.pasta = Path(pasta)
        self.modelo = Path(modelo)
        self.pasta.mkdir(exist_ok=True)

    # ---------------------------------------------------------------- arquivos

    def caminho(self, cod, mes, ano):
        return self.pasta / f"{mes:02d}-{ano}" / f"{cod}-{mes:02d}-{ano}.xlsx"

    def localizar(self, nome, mes, ano):
        """Retorna o caminho da planilha do colaborador, ou None se ela não existir."""
        caminho = self.caminho(self.colaboradores.obter_codigo(nome), mes, ano)
        return caminho if caminho.exists() else None

    def sem_planilha(self, mes, ano):
        """Retorna os colaboradores com pontos no mês, mas sem a planilha dele."""
        return [nome for nome in self.colaboradores.listar_nomes()
                if self.pontos.horarios_do_mes(nome, mes, ano)
                and not self.localizar(nome, mes, ano)]

    def anos_com_planilhas(self):
        """Retorna os anos que têm alguma pasta MM-AAAA."""
        return sorted({int(pasta.name[3:]) for pasta in self.pasta.glob("[0-1][0-9]-*")
                       if pasta.name[3:].isdigit()})

    # ----------------------------------------------------------------- geração

    def gerar_todas(self, mes, ano, exceto=()):
        """Gera as planilhas do mês e retorna os nomes cujos arquivos não puderam ser gravados."""
        falhas = []
        for nome in self.colaboradores.listar_nomes():
            if nome in exceto:
                continue
            try:
                self.gerar(nome, mes, ano)
            except PermissionError:
                falhas.append(nome)
        return falhas

    def com_horarios_so_na_planilha(self, mes, ano):
        """Retorna quem perderia horários se a planilha do mês fosse gerada de novo.

        Acontece quando os pontos já foram apagados em "Remover dados antigos".
        """
        return [nome for nome in self.colaboradores.listar_nomes()
                if self.horarios_so_na_planilha(nome, mes, ano)]

    def horarios_so_na_planilha(self, nome, mes, ano):
        """Retorna {data: [horários]} da planilha se o mês não tiver nenhum ponto no banco.

        Se houver pontos no banco, ou se a planilha não tiver horários, retorna {}.
        """
        caminho = self.localizar(nome, mes, ano)
        if not caminho or self.pontos.horarios_do_mes(nome, mes, ano):
            return {}
        sheet = self._abrir(caminho)[1]
        datas = [date(ano, mes, dia) for dia in range(1, monthrange(ano, mes)[1] + 1)]
        horarios = {data: self._valores({}, sheet, data) for data in datas}
        return horarios if any(map(any, horarios.values())) else {}

    def contexto_do_mes(self, nome, mes, ano):
        """Retorna (ocorrências, feriados), como calcular_situacao espera."""
        caminho = self.localizar(nome, mes, ano)
        if caminho:
            self._importar_atestados(self._abrir(caminho)[1], nome, mes, ano)
        return (self.ocorrencias.do_mes(self.colaboradores.obter_codigo(nome), mes, ano),
                self.feriados.do_ano(ano))

    def gerar(self, nome, mes, ano):
        """Cria (ou recria) a planilha do mês com o que está no banco."""
        cod = self.colaboradores.obter_codigo(nome)
        existente = self.localizar(nome, mes, ano)
        if existente:
            self._importar_atestados(self._abrir(existente)[1], nome, mes, ano)

        workbook = openpyxl.load_workbook(self.modelo)
        sheet_config, sheet_pontos = (workbook[aba] for aba in workbook.sheetnames[:2])
        sheet_config["C4"].value = datetime(ano, mes, 1)
        sheet_pontos["D4"].value = nome

        horarios = self.pontos.horarios_do_mes(nome, mes, ano)
        ocorrencias = self.ocorrencias.do_mes(cod, mes, ano)
        feriados = self.feriados.do_ano(ano)

        for dia in range(1, monthrange(ano, mes)[1] + 1):
            data = date(ano, mes, dia)
            valores = self._valores_do_banco(horarios, data)
            situacao = self.calcular_situacao(data, valores, ocorrencias, feriados)
            self._escrever_dia(sheet_pontos, data, valores, situacao, data in feriados)

        caminho = self.caminho(cod, mes, ano)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        workbook.save(caminho)

    def atualizar_dias(self, datas, nomes=None):
        """Reescreve só os dias informados nas planilhas que já existem.

        Sem nomes, atualiza todos os colaboradores. Retorna os nomes cujas planilhas não
        puderam ser gravadas (por exemplo, abertas no Excel).
        """
        meses = {}
        for data in datas:
            meses.setdefault((data.month, data.year), []).append(data)

        falhas = set()
        modelo = None
        for (mes, ano), dias in meses.items():
            feriados = self.feriados.do_ano(ano)
            for nome in nomes or self.colaboradores.listar_nomes():
                caminho = self.localizar(nome, mes, ano)
                if not caminho:
                    continue
                modelo = modelo or self._abrir(self.modelo)[1]
                try:
                    self._atualizar_arquivo(caminho, nome, dias, feriados, modelo)
                except PermissionError:
                    falhas.add(nome)
        return sorted(falhas)

    def _atualizar_arquivo(self, caminho, nome, dias, feriados, modelo):
        mes, ano = dias[0].month, dias[0].year
        workbook, sheet = self._abrir(caminho)
        self._importar_atestados(sheet, nome, mes, ano)
        horarios = self.pontos.horarios_do_mes(nome, mes, ano)
        ocorrencias = self.ocorrencias.do_mes(self.colaboradores.obter_codigo(nome), mes, ano)

        for data in dias:
            valores = self._valores(horarios, sheet, data)
            situacao = self.calcular_situacao(data, valores, ocorrencias, feriados)
            self._limpar_dia(sheet, modelo, data)
            self._escrever_dia(sheet, data, valores, situacao, data in feriados)
        workbook.save(caminho)

    # --------------------------------------------------------------- situações

    def situacoes_do_mes(self, nome, mes, ano):
        """Retorna {data: (situação, tem pontos)} para cada dia do mês."""
        caminho = self.localizar(nome, mes, ano)
        sheet = self._abrir(caminho)[1] if caminho else None
        if sheet:
            self._importar_atestados(sheet, nome, mes, ano)

        horarios = self.pontos.horarios_do_mes(nome, mes, ano)
        ocorrencias = self.ocorrencias.do_mes(self.colaboradores.obter_codigo(nome), mes, ano)
        feriados = self.feriados.do_ano(ano)

        situacoes = {}
        for dia in range(1, monthrange(ano, mes)[1] + 1):
            data = date(ano, mes, dia)
            valores = self._valores(horarios, sheet, data)
            situacoes[data] = (self.calcular_situacao(data, valores, ocorrencias, feriados),
                               any(valores))
        return situacoes

    @staticmethod
    def calcular_situacao(data, valores, ocorrencias, feriados):
        if data in feriados:
            # Quem trabalhou no feriado mantém os horários, que contam como hora extra
            return NORMAL if any(valores) else FERIADO

        lancada = ocorrencias.get(data.strftime("%d/%m/%Y"))
        if lancada is not None:
            return {oc.FALTA: FALTA, oc.ATESTADO: ATESTADO, oc.ABONO: NORMAL}[lancada]

        # Dias que ainda não chegaram não são falta
        if not any(valores) and data.weekday() != DOMINGO and data <= date.today():
            return FALTA
        return NORMAL

    @staticmethod
    def lancamentos_permitidos(data, situacao, tem_pontos, feriados):
        """Retorna as ocorrências que podem ser lançadas no dia: FALTA, ATESTADO ou ABONO."""
        if data in feriados:
            return set()
        if situacao == FALTA:
            return {oc.ATESTADO, oc.ABONO}
        if situacao == ATESTADO:
            return {oc.FALTA, oc.ABONO}
        # O atestado pode cobrir dias futuros, mas não dias trabalhados nem domingos
        if tem_pontos or data.weekday() == DOMINGO:
            return {oc.FALTA}
        return {oc.FALTA, oc.ATESTADO}

    @staticmethod
    def _valores_do_banco(horarios, data):
        texto = data.strftime("%d/%m/%Y")
        return [int(horarios.get((texto, tipo), 0)) for tipo in range(len(COLUNAS))]

    def _valores(self, horarios, sheet, data):
        """Horários do dia no banco ou, se não houver, os que já estão na planilha.

        Isso protege as planilhas de meses cujos pontos foram apagados em "Remover dados
        antigos".
        """
        valores = self._valores_do_banco(horarios, data)
        if any(valores) or sheet is None:
            return valores
        celulas = [sheet[f"{coluna}{self._linha(data)}"].value for coluna in COLUNAS]
        return [valor if isinstance(valor, int) else 0 for valor in celulas]

    def importar_todos_atestados(self, nome):
        """Importa os atestados de todas as planilhas do colaborador.

        Precisa ser feito antes de renomeá-lo, pois a planilha é reconhecida pelo nome.
        """
        cod = self.colaboradores.obter_codigo(nome)
        for caminho in self.pasta.glob(f"[0-1][0-9]-*/{cod}-*.xlsx"):
            mes, ano = caminho.parent.name.split("-")
            self._importar_atestados(self._abrir(caminho)[1], nome, int(mes), int(ano))

    def _importar_atestados(self, sheet, nome, mes, ano):
        """Leva para o banco os atestados que versões antigas gravavam só na planilha."""
        if sheet["D4"].value != nome:
            return
        cod = self.colaboradores.obter_codigo(nome)
        gravadas = self.ocorrencias.do_mes(cod, mes, ano)
        for dia in range(1, monthrange(ano, mes)[1] + 1):
            data = date(ano, mes, dia)
            if (sheet[f"{COLUNAS[0]}{self._linha(data)}"].value == ATESTADO
                    and data.strftime("%d/%m/%Y") not in gravadas):
                self.ocorrencias.definir(cod, data, oc.ATESTADO)

    # ----------------------------------------------------------------- células

    @staticmethod
    def _abrir(caminho):
        workbook = openpyxl.load_workbook(caminho)
        return workbook, workbook[workbook.sheetnames[1]]

    @staticmethod
    def _linha(data):
        return data.day + DESLOCAMENTO_LINHA

    def _limpar_dia(self, sheet, modelo, data):
        """Devolve a linha do dia ao estado do modelo, desfazendo a mesclagem."""
        linha = self._linha(data)
        intervalo = f"{COLUNAS[0]}{linha}:{COLUNAS[-1]}{linha}"
        if intervalo in {str(mesclado) for mesclado in sheet.merged_cells.ranges}:
            sheet.unmerge_cells(intervalo)

        for coluna in (COLUNA_TIPO_DIA, *COLUNAS):
            celula, original = sheet[f"{coluna}{linha}"], modelo[f"{coluna}{linha}"]
            celula.value = original.value
            for estilo in ("font", "fill", "border", "alignment", "number_format", "protection"):
                setattr(celula, estilo, copy(getattr(original, estilo)))

    def _escrever_dia(self, sheet, data, valores, situacao, feriado):
        linha = self._linha(data)
        for coluna, valor in zip(COLUNAS, valores):
            sheet[f"{coluna}{linha}"] = valor
        if feriado:
            sheet[f"{COLUNA_TIPO_DIA}{linha}"] = "F"
        if situacao == NORMAL:
            return

        sheet.merge_cells(start_row=linha, start_column=COL_INICIO,
                          end_row=linha, end_column=COL_FIM)
        celula = sheet[f"{COLUNAS[0]}{linha}"]
        celula.value = situacao
        celula.alignment = ALINHAMENTO_CENTRO
        celula.fill, celula.font = ESTILOS[situacao]
