"""Model das planilhas mensais de ponto (arquivos .xlsx)."""
from calendar import monthrange
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import column_index_from_string

import config

# Cada coluna corresponde a um tipo de ponto (0 a 3)
COLUNAS = ("D", "E", "F", "G")
COL_INICIO = column_index_from_string(COLUNAS[0])
COL_FIM = column_index_from_string(COLUNAS[-1])

# O dia 1 fica na linha 7 da planilha
DESLOCAMENTO_LINHA = 6
DOMINGO = 6

FALTA = "Falta sem Justificativa"
ATESTADO = "Falta com Atestado"

ALINHAMENTO_CENTRO = Alignment(horizontal="center", vertical="center")
PREENCHIMENTO_FALTA = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
PREENCHIMENTO_ATESTADO = PatternFill(start_color="ADCBFF", end_color="ADCBFF", fill_type="solid")
FONTE_FALTA = Font(color="FF0000", bold=True)
FONTE_ATESTADO = Font(color="0000FF", bold=True)


class PlanilhaModel:
    # Resultados possíveis de inserir_atestado
    SEM_FALTA = 0
    ATESTADO_INSERIDO = 1
    ATESTADO_JA_EXISTE = 2

    def __init__(self, colaboradores, pontos,
                 pasta=config.PASTA_PLANILHAS, modelo=config.MODELO_PLANILHA):
        self.colaboradores = colaboradores
        self.pontos = pontos
        self.pasta = Path(pasta)
        self.modelo = Path(modelo)
        self.pasta.mkdir(exist_ok=True)

    def caminho(self, cod, mes, ano):
        return self.pasta / f"{mes:02d}-{ano}" / f"{cod}-{mes:02d}-{ano}.xlsx"

    def localizar(self, nome, mes, ano):
        """Retorna o caminho da planilha do colaborador, ou None se ela não existir."""
        caminho = self.caminho(self.colaboradores.obter_codigo(nome), mes, ano)
        return caminho if caminho.exists() else None

    def gerar_todas(self, mes, ano):
        for nome in self.colaboradores.listar_nomes():
            self.gerar(nome, mes, ano)

    def gerar(self, nome, mes, ano, marcar_faltas=True):
        """Cria (ou recria) a planilha do mês a partir dos pontos gravados."""
        workbook = openpyxl.load_workbook(self.modelo)
        nome_config, nome_pontos = workbook.sheetnames[:2]
        sheet_config, sheet_pontos = workbook[nome_config], workbook[nome_pontos]

        sheet_config["C4"].value = datetime(ano, mes, 1)
        sheet_pontos["D4"].value = nome

        horarios = self.pontos.horarios_do_mes(nome, mes, ano)
        total_dias = monthrange(ano, mes)[1]

        for dia in range(1, total_dias + 1):
            data = datetime(ano, mes, dia)
            data_texto = data.strftime("%d/%m/%Y")
            linha = dia + DESLOCAMENTO_LINHA

            valores = [int(horarios.get((data_texto, tipo), 0)) for tipo in range(len(COLUNAS))]
            for coluna, valor in zip(COLUNAS, valores):
                sheet_pontos[f"{coluna}{linha}"] = valor

            if marcar_faltas and not any(valores) and data.weekday() != DOMINGO:
                self._marcar_falta(sheet_pontos, dia)

        caminho = self.caminho(self.colaboradores.obter_codigo(nome), mes, ano)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        workbook.save(caminho)

    def inserir_falta(self, caminho, dia):
        workbook, sheet = self._abrir(caminho)
        self._marcar_falta(sheet, dia)
        workbook.save(caminho)

    def inserir_atestado(self, caminho, dia):
        """Troca a falta do dia por um atestado. Retorna uma das constantes da classe."""
        workbook, sheet = self._abrir(caminho)
        celula = self._celula_do_dia(sheet, dia)

        if celula.value == ATESTADO:
            return self.ATESTADO_JA_EXISTE
        if celula.value != FALTA:
            return self.SEM_FALTA

        celula.value = ATESTADO
        celula.fill = PREENCHIMENTO_ATESTADO
        celula.font = FONTE_ATESTADO
        workbook.save(caminho)
        return self.ATESTADO_INSERIDO

    @staticmethod
    def _abrir(caminho):
        workbook = openpyxl.load_workbook(caminho)
        return workbook, workbook[workbook.sheetnames[1]]

    @staticmethod
    def _celula_do_dia(sheet, dia):
        return sheet[f"{COLUNAS[0]}{dia + DESLOCAMENTO_LINHA}"]

    def _marcar_falta(self, sheet, dia):
        linha = dia + DESLOCAMENTO_LINHA
        sheet.merge_cells(start_row=linha, start_column=COL_INICIO,
                          end_row=linha, end_column=COL_FIM)
        celula = self._celula_do_dia(sheet, dia)
        celula.alignment = ALINHAMENTO_CENTRO
        celula.value = FALTA
        celula.fill = PREENCHIMENTO_FALTA
        celula.font = FONTE_FALTA
