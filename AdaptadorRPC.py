import xmlrpc.client
from Exceptions import (EstoqueError, ProdutoNaoEncontradoError,
                        EstoqueInsuficienteError, QuantidadeInvalidaError,
                        ProdutoJaExistenteError, NomeInvalidoError)

CODIGOS: dict[type[EstoqueError], int]= {
    ProdutoNaoEncontradoError: 2,
    EstoqueInsuficienteError: 3,
    QuantidadeInvalidaError: 4,
    ProdutoJaExistenteError: 5,
    NomeInvalidoError: 6,
}
CODIGO_METODO_INVALIDO = 99
CODIGO_ERRO_GENERICO = 1


class AdaptadorRPC:
    def __init__(self, service):
        self.service = service

    def _listMethods(self):
        return [m for m in dir(self.service)
                if not m.startswith("_") and callable(getattr(self.service, m))]

    def _dispatch(self, metodo, params):
        # impede acesso a atributos internos (repo, _lock, etc.)
        if metodo.startswith("_"):
            raise xmlrpc.client.Fault(CODIGO_METODO_INVALIDO, f"Método inexistente: {metodo}")
        funcao = getattr(self.service, metodo, None)
        if not callable(funcao):
            raise xmlrpc.client.Fault(CODIGO_METODO_INVALIDO, f"Método inexistente: {metodo}")
        try:
            return funcao(*params)
        except EstoqueError as e:
            codigo = CODIGOS.get(type(e), CODIGO_ERRO_GENERICO)
            raise xmlrpc.client.Fault(codigo, str(e))