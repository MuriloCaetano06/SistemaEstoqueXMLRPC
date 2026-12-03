import datetime
import threading
from Exceptions import (ProdutoNaoEncontradoError,
                        EstoqueInsuficienteError,
                        QuantidadeInvalidaError,
                        ProdutoJaExistenteError,
                        NomeInvalidoError)

class EstoqueService:

    def __init__(self, repositorio):
        self.repo = repositorio
        self._lock = threading.RLock()

    def _buscar_produto_validado(self, produto):
        quantidade_produto = self.repo.buscar_produto(produto)
        if quantidade_produto is None:
            raise ProdutoNaoEncontradoError(f"Produto inexistente: {produto}")
        return quantidade_produto


    def adicionar_item(self, produto, quantidade):
        """
        Descrição:
            Adiciona uma quantidade ao estoque do produto.

        Retorno:
            Confirmação da nova quantidade em estoque ou erro
            ("Produto inexistente").
        """
        produto = produto.strip().lower()
        if quantidade <= 0:
            raise QuantidadeInvalidaError(f"Quantidade invalida: {quantidade}")
        with self._lock:
            self._buscar_produto_validado(produto)
            with self.repo.transacao():
                self.repo.movimentar_estoque(produto, quantidade, "ENTRADA")
            return self.consultar_estoque(produto)

    def remover_item(self, produto, quantidade):
        """
        Descrição:
            Remove quantidade do estoque, caso haja disponível.

        Retorno:
            Sucesso ou erro
            ("Estoque insuficiente", "Produto não encontrado").
        """
        if quantidade <= 0:
            raise QuantidadeInvalidaError(f"Quantidade invalida: {quantidade}")
        produto = produto.strip().lower()
        with self._lock:
            quantidade_produto = self._buscar_produto_validado(produto)
            if quantidade_produto < quantidade:
                raise EstoqueInsuficienteError(f"Estoque insuficiente. Estoque disponivel:{quantidade_produto}")
            with self.repo.transacao():
                self.repo.movimentar_estoque(produto, quantidade * -1, "SAIDA")
            return self.consultar_estoque(produto)

    def consultar_estoque(self, produto) -> int:
        """
        Descrição:
            Retorna a quantidade atual disponível em estoque.

        Retorno:
            Número inteiro ou erro.
        """
        produto = produto.strip().lower()
        with self._lock:
            return self._buscar_produto_validado(produto)

    def listar_estoque (self) -> list[tuple[str, int]]:
        """
        Descrição:
            Retorna a lista de todos os produtos com suas quantidades.

        Retorno:
            Lista de tuplas (produto, quantidade).
        """
        with self._lock:
            return self.repo.listar_produtos()


    def historico_movimentacoes(self, produto) -> list[tuple[datetime.datetime, str , int]]:
        """
        Descrição:
            Exibe o histórico de entradas e saídas do produto.

        Retorno:
            Lista de movimentações com data, tipo (entrada/saída)
            e quantidade.
        """
        produto = produto.strip().lower()
        with self._lock:
            self._buscar_produto_validado(produto)
            return self.repo.historico(produto)

    def cadastrar_produto(self, produto, quantidade=0):
        """

        Como a função adicionar_item joga um erro quando o produto não existe, é necessário  um metodo para criar
        produtos novos.
        """
        produto = produto.strip().lower()
        if not produto:
            raise NomeInvalidoError("Nome do produto não pode ser vazio")
        if quantidade < 0:
            raise QuantidadeInvalidaError(f"Quantidade invalida: {quantidade}")
        with self._lock:
            quantidade_produto = self.repo.buscar_produto(produto)
            if quantidade_produto is None:
                with self.repo.transacao():
                    self.repo.criar_produto(produto)
                    if quantidade > 0:
                        self.repo.movimentar_estoque(produto, quantidade, "ENTRADA")
            else:
                raise ProdutoJaExistenteError(f"Produto já existe. Quantidade: {quantidade_produto}")
            return self.repo.buscar_produto(produto)