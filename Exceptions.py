class EstoqueError(Exception):pass
class ProdutoNaoEncontradoError(EstoqueError): pass
class EstoqueInsuficienteError(EstoqueError): pass
class QuantidadeInvalidaError(EstoqueError): pass
class ProdutoJaExistenteError(EstoqueError): pass
class NomeInvalidoError(EstoqueError): pass