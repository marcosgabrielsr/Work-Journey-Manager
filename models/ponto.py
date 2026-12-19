"""Model dos pontos (pontos.bd).

O tipo do ponto é o momento do dia: 0 = início do turno, 1 = saída para o almoço,
2 = retorno do almoço, 3 = fim do turno.

A origem diz como o horário foi informado, e registrado_em é o momento real
(DD/MM/AAAA HH:MM) em que o ponto foi gravado ou alterado pela última vez. Pontos
gravados antes de essas colunas existirem ficam com NULL, pois não há como saber.
"""
from datetime import datetime

import config
from models.banco import conectar


ORIGEM_AUTOMATICA = 0  # horário do computador
ORIGEM_MANUAL = 1      # digitado pelo próprio colaborador
ORIGEM_ADMIN = 2       # incluído ou alterado pelo administrador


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
                    tipo INTEGER NOT NULL,
                    origem INTEGER,
                    registrado_em CHAR(16)
                );
            """)
            # Atualiza bancos criados antes de essas colunas existirem
            existentes = [coluna[1] for coluna in conn.execute("PRAGMA table_info(pontos)")]
            for coluna, tipo in (("origem", "INTEGER"), ("registrado_em", "CHAR(16)")):
                if coluna not in existentes:
                    conn.execute(f"ALTER TABLE pontos ADD COLUMN {coluna} {tipo}")

    @staticmethod
    def _momento_atual():
        return datetime.now().strftime("%d/%m/%Y %H:%M")

    def adicionar(self, nome, horario, data, tipo, origem):
        with conectar(self.caminho) as conn:
            conn.execute(
                """INSERT INTO pontos (nome_pontos, horario, data, tipo, origem, registrado_em)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (nome, horario, data, tipo, origem, self._momento_atual()),
            )

    def registrar_hoje(self, nome, tipo, horario_manual=None):
        """Grava o ponto de hoje com a hora do computador ou com a digitada (HHMM)."""
        agora = datetime.now()
        origem = ORIGEM_AUTOMATICA if horario_manual is None else ORIGEM_MANUAL
        self.adicionar(nome, horario_manual or agora.strftime("%H%M"),
                       agora.strftime("%d/%m/%Y"), tipo, origem)

    def alterar(self, cod, nome, horario, data, tipo, origem):
        with conectar(self.caminho) as conn:
            conn.execute(
                """UPDATE pontos SET nome_pontos = ?, horario = ?, data = ?, tipo = ?,
                   origem = ?, registrado_em = ? WHERE cod = ?""",
                (nome, horario, data, tipo, origem, self._momento_atual(), cod),
            )

    def renomear_colaborador(self, nome_antigo, nome_novo):
        """Passa os pontos para o novo nome, pois eles são ligados ao nome."""
        with conectar(self.caminho) as conn:
            conn.execute(
                "UPDATE pontos SET nome_pontos = ? WHERE nome_pontos = ? COLLATE NOCASE",
                (nome_novo, nome_antigo))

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
                f"""SELECT cod, nome_pontos, horario, data, tipo, origem, registrado_em
                    FROM pontos {onde} ORDER BY nome_pontos ASC""",
                valores,
            ).fetchall()

    def registrados_hoje(self, nome):
        """Retorna um dicionário {tipo: horário} com o que o colaborador já registrou hoje."""
        hoje = datetime.now().strftime("%d/%m/%Y")
        return {tipo: horario for _, _, horario, _, tipo, *_ in self.buscar(nome, hoje)}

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
