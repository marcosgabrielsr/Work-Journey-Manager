"""Model dos pontos (pontos.bd).

O tipo do ponto é o momento do dia: 0 = início do turno, 1 = saída para o almoço,
2 = retorno do almoço, 3 = fim do turno.

A origem diz como o horário foi informado, e registrado_em é o momento real
(DD/MM/AAAA HH:MM) em que o ponto foi gravado ou alterado pela última vez. Pontos
gravados antes de essas colunas existirem ficam com NULL, pois não há como saber.
"""
import re
from datetime import datetime

import config
from models.banco import conectar, fazer_backup


ORIGEM_AUTOMATICA = 0  # horário do computador
ORIGEM_MANUAL = 1      # digitado pelo próprio colaborador
ORIGEM_ADMIN = 2       # incluído ou alterado pelo administrador

DATA_ISO = "substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2)"
# Recebe o mês (MM) e o ano (AAAA) atuais
FORA_DO_MES_ATUAL = f"(strftime('%m', {DATA_ISO}) != ? OR strftime('%Y', {DATA_ISO}) != ?)"


def normalizar_horario(texto):
    """Converte HH:MM, HHMM ou HMM para HHMM. Retorna None se o horário for inválido."""
    partes = re.fullmatch(r"([0-9]{1,2}):?([0-9]{2})", texto.strip())
    if not partes or int(partes[1]) > 23 or int(partes[2]) > 59:
        return None
    return f"{int(partes[1]):02d}{partes[2]}"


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

    def existe(self, cod):
        with conectar(self.caminho) as conn:
            return conn.execute("SELECT 1 FROM pontos WHERE cod = ?", (cod,)).fetchone() is not None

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

    def _pontos_do_mes(self, nome, mes, ano):
        with conectar(self.caminho) as conn:
            return conn.execute(
                """SELECT data, tipo, horario, origem FROM pontos
                   WHERE nome_pontos = ? COLLATE NOCASE AND data LIKE ?
                   ORDER BY cod""",
                (nome, f"__/{mes:02d}/{ano}"),
            ).fetchall()

    def horarios_do_mes(self, nome, mes, ano):
        """Retorna {(data, tipo): horário em HHMM}, ignorando os horários inválidos."""
        horarios = {}
        for data, tipo, texto, _ in self._pontos_do_mes(nome, mes, ano):
            horario = normalizar_horario(texto)
            if horario:
                # Se houver pontos repetidos, vale o primeiro que foi gravado
                horarios.setdefault((data, tipo), horario)
        return horarios

    def detalhes_do_mes(self, nome, mes, ano):
        """Retorna {(data, tipo): (horário em HHMM ou None se inválido, texto, origem)}.

        Se houver pontos repetidos, retorna o que vai para a planilha.
        """
        detalhes = {}
        for data, tipo, texto, origem in self._pontos_do_mes(nome, mes, ano):
            atual = detalhes.get((data, tipo))
            horario = normalizar_horario(texto)
            if atual is None or (atual[0] is None and horario):
                detalhes[data, tipo] = (horario, texto, origem)
        return detalhes

    def definir_horarios(self, nome, horarios):
        """Grava {(data, tipo): horário em HHMM, ou None para apagar} de uma só vez.

        Se algo falhar, nada é gravado. Pontos repetidos são reduzidos a um.
        """
        agora = self._momento_atual()
        with conectar(self.caminho) as conn:
            for (data, tipo), horario in horarios.items():
                codigos = [cod for cod, in conn.execute(
                    """SELECT cod FROM pontos
                       WHERE nome_pontos = ? COLLATE NOCASE AND data = ? AND tipo = ?
                       ORDER BY cod""", (nome, data, tipo))]
                if horario and codigos:
                    conn.execute(
                        "UPDATE pontos SET horario = ?, origem = ?, registrado_em = ? WHERE cod = ?",
                        (horario, ORIGEM_ADMIN, agora, codigos.pop(0)))
                elif horario:
                    conn.execute(
                        """INSERT INTO pontos (nome_pontos, horario, data, tipo, origem, registrado_em)
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (nome, horario, data, tipo, ORIGEM_ADMIN, agora))
                conn.executemany("DELETE FROM pontos WHERE cod = ?", [(cod,) for cod in codigos])

    def horarios_invalidos(self, nome, mes, ano):
        """Retorna [(data, horário)] dos pontos do mês com horário inválido."""
        return [(data, horario) for data, _, horario, _ in self._pontos_do_mes(nome, mes, ano)
                if normalizar_horario(horario) is None]

    def contar_fora_do_mes_atual(self):
        """Retorna [(MM/AAAA, quantidade)] do que remover_fora_do_mes_atual apagaria."""
        with conectar(self.caminho) as conn:
            return conn.execute(
                f"""SELECT substr(data, 4, 7), COUNT(*) FROM pontos
                    WHERE {FORA_DO_MES_ATUAL}
                    GROUP BY substr(data, 4, 7) ORDER BY substr(data, 7, 4), substr(data, 4, 2)""",
                self._mes_e_ano_atuais()).fetchall()

    def remover_fora_do_mes_atual(self):
        """Faz um backup, apaga os pontos que não são do mês atual e retorna o backup."""
        backup = fazer_backup(self.caminho)
        with conectar(self.caminho) as conn:
            conn.execute(f"DELETE FROM pontos WHERE {FORA_DO_MES_ATUAL}", self._mes_e_ano_atuais())
        return backup

    @staticmethod
    def _mes_e_ano_atuais():
        agora = datetime.now()
        return agora.strftime("%m"), agora.strftime("%Y")
