"""Model dos colaboradores (colab.bd)."""
import config
from models.banco import conectar
from models.criptografia import conferir, esta_protegida, proteger


class ColaboradorModel:
    def __init__(self, caminho=config.BD_COLABORADORES):
        self.caminho = caminho
        self._criar_tabela()
        self._proteger_senhas_antigas()

    def _criar_tabela(self):
        with conectar(self.caminho) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS colab (
                    cod INTEGER PRIMARY KEY,
                    nome_colab CHAR(40) NOT NULL,
                    senha CHAR(40) NOT NULL
                );
            """)

    def _proteger_senhas_antigas(self):
        """Converte as senhas que versões antigas gravavam em texto puro."""
        with conectar(self.caminho) as conn:
            # Sem isto, o texto antigo poderia continuar em partes livres do arquivo
            conn.execute("PRAGMA secure_delete = ON")
            antigas = [(proteger(senha), cod)
                       for cod, senha in conn.execute("SELECT cod, senha FROM colab").fetchall()
                       if senha and not esta_protegida(senha)]
            conn.executemany("UPDATE colab SET senha = ? WHERE cod = ?", antigas)
        if antigas:
            with conectar(self.caminho) as conn:
                conn.execute("VACUUM")

    def listar(self):
        """Retorna uma lista de (código, nome), em ordem alfabética."""
        with conectar(self.caminho) as conn:
            return conn.execute(
                "SELECT cod, nome_colab FROM colab ORDER BY nome_colab ASC"
            ).fetchall()

    def listar_nomes(self):
        return [nome for _, nome in self.listar()]

    def adicionar(self, nome, senha):
        with conectar(self.caminho) as conn:
            conn.execute(
                "INSERT INTO colab (nome_colab, senha) VALUES (?, ?)", (nome, proteger(senha))
            )

    def renomear(self, cod, nome):
        with conectar(self.caminho) as conn:
            conn.execute("UPDATE colab SET nome_colab = ? WHERE cod = ?", (nome, cod))

    def definir_senha(self, cod, senha):
        with conectar(self.caminho) as conn:
            conn.execute("UPDATE colab SET senha = ? WHERE cod = ?", (proteger(senha), cod))

    def excluir(self, cod):
        with conectar(self.caminho) as conn:
            conn.execute("DELETE FROM colab WHERE cod = ?", (cod,))

    def obter_nome(self, cod):
        """Retorna o nome do colaborador, ou None se o código não existir."""
        with conectar(self.caminho) as conn:
            linha = conn.execute("SELECT nome_colab FROM colab WHERE cod = ?", (cod,)).fetchone()
        return linha[0] if linha else None

    def nome_em_uso(self, nome, exceto=None):
        """Indica se outro colaborador, além do código em exceto, já tem esse nome."""
        with conectar(self.caminho) as conn:
            return conn.execute(
                "SELECT 1 FROM colab WHERE nome_colab = ? COLLATE NOCASE AND cod IS NOT ?",
                (nome, exceto)).fetchone() is not None

    def obter_codigo(self, nome):
        """Retorna o código do colaborador, ou None se ele não existir."""
        return self._obter_campo("cod", nome)

    def tem_senha(self, nome):
        return bool(self._obter_campo("senha", nome))

    def verificar_senha(self, nome, senha):
        return conferir(senha, self._obter_campo("senha", nome) or "")

    def _obter_campo(self, campo, nome):
        # "campo" é sempre um valor fixo definido nesta classe, nunca vem do usuário
        with conectar(self.caminho) as conn:
            linha = conn.execute(
                f"SELECT {campo} FROM colab WHERE nome_colab = ? COLLATE NOCASE", (nome,)
            ).fetchone()
        return linha[0] if linha else None
