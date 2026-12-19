"""Model dos pontos (pontos.bd).

O tipo do ponto é o momento do dia: 0 = início do turno, 1 = saída para o almoço,
2 = retorno do almoço, 3 = fim do turno.
"""
from datetime import datetime

import config
from models.banco import conectar


class PontoModel:
    def __init__(self, caminho=config.BD_PONTOS):
        self.caminho = caminho
        self._criar_tabela()

    def _criar_tabela(self):
        with conectar(self.caminho) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pontos(
                    cod INTEGER PRIMARY KEY,
                    nome_pontos CHAR(40) NOT NULL,
                    horario CHAR(8) NOT NULL,
                    data CHAR(10) NOT NULL,
                    tipo INTEGER NOT NULL
                );
            """)

    def adicionar(self, nome, horario, data, tipo):
        with conectar(self.caminho) as conn:
            conn.execute(
                "INSERT INTO pontos (nome_pontos, horario, data, tipo) VALUES (?, ?, ?, ?)",
                (nome, horario, data, tipo),
            )

    def registrar_agora(self, nome, tipo):
        """Grava o ponto com a data e a hora atuais do computador."""
        agora = datetime.now()
        self.adicionar(nome, agora.strftime("%H%M"), agora.strftime("%d/%m/%Y"), tipo)

    def alterar(self, cod, nome, horario, data, tipo):
        with conectar(self.caminho) as conn:
            conn.execute(
                """UPDATE pontos SET nome_pontos = ?, horario = ?, data = ?, tipo = ?
                   WHERE cod = ?""",
                (nome, horario, data, tipo, cod),
            )

    def excluir(self, cod):
        with conectar(self.caminho) as conn:
            conn.execute("DELETE FROM pontos WHERE cod = ?", (cod,))

    def buscar(self, nome=None, data=None):
        """Lista os pontos, filtrando por nome e/ou pelo começo da data."""
        condicoes, valores = [], []
        if nome is not None:
            condicoes.append("nome_pontos = ? COLLATE NOCASE")
            valores.append(nome)
        if data is not None:
            condicoes.append("data LIKE ?")
            valores.append(data + "%")

        onde = f"WHERE {' AND '.join(condicoes)}" if condicoes else ""
        with conectar(self.caminho) as conn:
            return conn.execute(
                f"""SELECT cod, nome_pontos, horario, data, tipo
                    FROM pontos {onde} ORDER BY nome_pontos ASC""",
                valores,
            ).fetchall()

    def tipos_registrados_hoje(self, nome):
        """Retorna o conjunto de tipos que o colaborador já registrou hoje."""
        hoje = datetime.now().strftime("%d/%m/%Y")
        return {tipo for *_, tipo in self.buscar(nome, hoje)}

    def horarios_do_mes(self, nome, mes, ano):
        """Retorna um dicionário {(data, tipo): horário} com os pontos do mês."""
        with conectar(self.caminho) as conn:
            linhas = conn.execute(
                """SELECT data, tipo, horario FROM pontos
                   WHERE nome_pontos = ? COLLATE NOCASE AND data LIKE ?
                   ORDER BY cod""",
                (nome, f"__/{mes:02d}/{ano}"),
            ).fetchall()

        horarios = {}
        for data, tipo, horario in linhas:
            # Se houver pontos repetidos, vale o primeiro que foi gravado
            horarios.setdefault((data, tipo), horario)
        return horarios

    def remover_meses_anteriores(self):
        """Apaga todos os pontos que não são do mês atual."""
        agora = datetime.now()
        data_iso = "substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2)"
        with conectar(self.caminho) as conn:
            conn.execute(
                f"""DELETE FROM pontos
                    WHERE strftime('%m', {data_iso}) != ? OR strftime('%Y', {data_iso}) != ?""",
                (agora.strftime("%m"), agora.strftime("%Y")),
            )
