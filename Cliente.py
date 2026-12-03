import xmlrpc.client
import os

URL = os.environ.get("ESTOQUE_URL", "http://127.0.0.1:8080/RPC2")
MENU = """
    === Controle de Estoque ===
    1 - Cadastrar produto
    2 - Adicionar item
    3 - Remover item
    4 - Consultar estoque
    5 - Listar estoque
    6 - Histórico de movimentações
    0 - Sair
"""
NOME = 1
NOME_E_QUANT=2

def _receber_info_produto(escolha):
    nome_produto = input("Nome do produto:")
    if escolha == NOME_E_QUANT:
        quantidade = ler_int("Quantidade:")
        return nome_produto, quantidade
    return nome_produto

def ler_int(texto) -> int:
    while True:
        try:
            numero = int(input(texto))
            break
        except ValueError:
            print("A entrada deve ser um numero inteiro.")
    return numero


def main():
    proxy = xmlrpc.client.ServerProxy(URL, allow_none=True)
    while True:
        try:
            print(MENU)
            opcao = ler_int("Escolha:")
            match opcao:
                case 0:
                    return
                case 1:
                    nome_produto, quantidade = _receber_info_produto(NOME_E_QUANT)
                    proxy.cadastrar_produto(nome_produto, quantidade)
                    print(f"Sucesso. Quantidade em estoque: {proxy.consultar_estoque(nome_produto)}")
                case 2:
                    nome_produto, quantidade = _receber_info_produto(NOME_E_QUANT)
                    print(f"Sucesso. Novo valor no estoque: {proxy.adicionar_item(nome_produto, quantidade)}")
                case 3:
                    nome_produto, quantidade = _receber_info_produto(NOME_E_QUANT)
                    print(f"Sucesso. Novo valor no estoque: {proxy.remover_item(nome_produto, quantidade)}")
                case 4:
                    nome_produto = _receber_info_produto(NOME)
                    print(f"Sucesso. Valor no estoque: {proxy.consultar_estoque(nome_produto)}")
                case 5:
                    print(f"Lista de produtos em estoque:")
                    for produto in proxy.listar_estoque():
                        print(f"{produto[0]}: {produto[1]}")
                case 6:
                    nome_produto = _receber_info_produto(NOME)
                    print(f"Historico de transações de {nome_produto}:")
                    for movimentacao in proxy.historico_movimentacoes(nome_produto):
                        print(f"{movimentacao[0]}: {movimentacao[1]}, quantidade: {movimentacao[2]}")

                case _:
                    print("Escolha não corresponde a nenhuma opção.")
        except xmlrpc.client.Fault as f:
            print(f"Erro: {f.faultString}")
        except OSError:
            print("Não foi possível conectar ao servidor.")

if __name__ == "__main__":
    main()