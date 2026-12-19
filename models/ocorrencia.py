"""Model das faltas e dos atestados (tabela ocorrencias, em pontos.bd).

Guarda só o que foi lançado pelo administrador. A falta de quem não registrou nenhum
ponto no dia é automática e não precisa estar aqui.
"""
import config
from models.banco import conectar

FALTA = 1     # falta lançada à mão, mesmo que haja pontos no dia
ATESTADO = 2  # falta justificada
ABONO = 3     # falta removida: o dia não conta como falta, mesmo sem pontos


class OcorrenciaModel:
    def __init__(self, caminho=config.BD_PONTOS):
        self.caminho = caminho
        with conectar(self.caminho) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ocorrencias (
                    cod_colab INTEGER NOT NULL,
                    data CHAR(10) NOT NULL,
                    tipo INTEGER NOT NULL,
                    PRIMARY KEY (cod_colab, data)
                );
            """)

    def definir(self, cod_colab, data, tipo):
        """Grava a ocorrência do dia, substituindo a anterior se houver."""
        with conectar(self.caminho) as conn:
            conn.execute("INSERT OR REPLACE INTO ocorrencias VALUES (?, ?, ?)",
                         (cod_colab, data.strftime("%d/%m/%Y"), tipo))

    def do_mes(self, cod_colab, mes, ano):
        """Retorna um dicionário {data (texto): tipo} com as ocorrências do mês."""
        with conectar(self.caminho) as conn:
            return dict(conn.execute(
                "SELECT data, tipo FROM ocorrencias WHERE cod_colab = ? AND data LIKE ?",
                (cod_colab, f"__/{mes:02d}/{ano}")))

    def excluir_do_colaborador(self, cod_colab):
        """Necessário porque o código pode ser reaproveitado por um novo colaborador."""
        with conectar(self.caminho) as conn:
            conn.execute("DELETE FROM ocorrencias WHERE cod_colab = ?", (cod_colab,))
