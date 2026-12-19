"""Model dos feriados (tabela feriados, em pontos.bd).

Cada feriado é definido uma única vez e vale para todos os colaboradores. Um feriado
anual se repete no mesmo dia e mês, a partir do ano em que foi cadastrado.
"""
from datetime import date, timedelta

import config
from models.banco import conectar

# (dia, mês, nome, primeiro ano em que foi feriado nacional, ou 0 se sempre foi)
NACIONAIS_FIXOS = (
    (1, 1, "Confraternização Universal", 0),
    (21, 4, "Tiradentes", 0),
    (1, 5, "Dia do Trabalho", 0),
    (7, 9, "Independência do Brasil", 0),
    (12, 10, "Nossa Senhora Aparecida", 0),
    (2, 11, "Finados", 0),
    (15, 11, "Proclamação da República", 0),
    (20, 11, "Dia da Consciência Negra", 2024),
    (25, 12, "Natal", 0),
)


def calcular_pascoa(ano):
    """Retorna o domingo de Páscoa (algoritmo de Meeus/Jones/Butcher)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    mes, dia = divmod(h + m - 7 * n + 114, 31)
    return date(ano, mes, dia + 1)


def calcular_nacionais(ano):
    """Retorna {data: nome} com os feriados nacionais do ano."""
    feriados = {date(ano, mes, dia): nome
                for dia, mes, nome, desde in NACIONAIS_FIXOS if ano >= desde}
    feriados[calcular_pascoa(ano) - timedelta(days=2)] = "Sexta-feira Santa"
    return feriados


def calcular_facultativos(ano):
    """Retorna {data: nome} com os dias que muitos lugares tratam como feriado."""
    pascoa = calcular_pascoa(ano)
    return {
        pascoa - timedelta(days=48): "Carnaval (segunda)",
        pascoa - timedelta(days=47): "Carnaval (terça)",
        pascoa + timedelta(days=60): "Corpus Christi",
    }


class FeriadoModel:
    def __init__(self, caminho=config.BD_PONTOS):
        self.caminho = caminho
        with conectar(self.caminho) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS feriados (
                    cod INTEGER PRIMARY KEY,
                    dia INTEGER NOT NULL,
                    mes INTEGER NOT NULL,
                    ano INTEGER NOT NULL,
                    nome CHAR(40) NOT NULL,
                    anual INTEGER NOT NULL
                );
            """)

    def listar(self, ano):
        """Retorna [(código, data, nome, anual)] do ano, em ordem de data."""
        with conectar(self.caminho) as conn:
            linhas = conn.execute(
                """SELECT cod, dia, mes, nome, anual FROM feriados
                   WHERE ano = ? OR (anual = 1 AND ano < ?) ORDER BY mes, dia, cod""",
                (ano, ano)).fetchall()

        feriados = []
        for cod, dia, mes, nome, anual in linhas:
            try:
                feriados.append((cod, date(ano, mes, dia), nome, bool(anual)))
            except ValueError:
                pass  # 29/02 em ano que não é bissexto
        return feriados

    def do_ano(self, ano):
        return {data: nome for _, data, nome, _ in self.listar(ano)}

    def em(self, data):
        """Retorna o nome do feriado na data, ou None."""
        return self.do_ano(data.year).get(data)

    def faltam_nacionais(self, ano):
        """Indica se nenhum feriado nacional do ano foi cadastrado."""
        return not calcular_nacionais(ano).keys() & self.do_ano(ano).keys()

    def adicionar(self, feriados, anual=False):
        """Grava os feriados de {data: nome} e retorna as datas novas.

        Datas que já são feriado são ignoradas.
        """
        novas = [data for data in sorted(feriados) if self.em(data) is None]
        with conectar(self.caminho) as conn:
            conn.executemany(
                "INSERT INTO feriados (dia, mes, ano, nome, anual) VALUES (?, ?, ?, ?, ?)",
                [(d.day, d.month, d.year, feriados[d], int(anual)) for d in novas])
        return novas

    def excluir(self, cod):
        with conectar(self.caminho) as conn:
            conn.execute("DELETE FROM feriados WHERE cod = ?", (cod,))
