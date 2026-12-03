import sqlite3
import datetime
from contextlib import contextmanager
class EstoqueRepositorio:

    def __init__(self, path="app.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)

        self.cursor = self.conn.cursor()

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS produtos (
            nome TEXT NOT NULL UNIQUE,
            quantidade INTEGER NOT NULL
            )
            """
        )
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS historico (
            produto TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            data TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    @contextmanager
    def transacao(self):

        try:
            yield
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def buscar_produto(self, produto) -> int:
        self.cursor.execute(
            """
            SELECT quantidade FROM produtos
            WHERE nome = ?
            """,
            (produto,)
        )
        retorno = self.cursor.fetchone()
        return retorno[0] if retorno else None

    def movimentar_estoque(self, produto, quantidade, tipo):
        data_e_hora = datetime.datetime.now()
        self.cursor.execute(
            """
            INSERT INTO historico(
            produto,
            quantidade,
            tipo,
            data
            )
            VALUES(?,?,?,?)
            """,
            (produto, abs(quantidade), tipo, data_e_hora)
        )
        self.cursor.execute("""
            UPDATE produtos 
            SET quantidade = quantidade + ? 
            WHERE nome = ?
            """,
            (quantidade,produto)
            )

    def listar_produtos(self) -> list[tuple[str, int]]:
        self.cursor.execute("""
        SELECT nome, quantidade 
        FROM produtos
        """)
        return self.cursor.fetchall()

    def historico(self, produto) -> list[tuple[datetime.datetime,str, int]]:
        self.cursor.execute(
            """
            SELECT data, tipo, quantidade 
            FROM historico
            WHERE produto = ?
            ORDER BY data
            """,
            (produto,)
        )
        return self.cursor.fetchall()

    def criar_produto(self, produto):
        self.cursor.execute(
            """
            INSERT INTO produtos(
            nome,
            quantidade
            )
            VALUES(?,?)
            """,
            (produto,0)
        )