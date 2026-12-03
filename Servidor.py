from socketserver import ThreadingMixIn
from xmlrpc.server import SimpleXMLRPCServer
from EstoqueRepositorio import EstoqueRepositorio
from EstoqueService import EstoqueService
from AdaptadorRPC import AdaptadorRPC
import os

class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    pass

HOST = os.environ.get("ESTOQUE_HOST", "0.0.0.0")
PORT = int(os.environ.get("ESTOQUE_PORT", "8080"))
def main():
    server = ThreadedXMLRPCServer((HOST, PORT), allow_none=True)
    repo = EstoqueRepositorio()
    service = EstoqueService(repo)
    adaptador = AdaptadorRPC(service)
    server.register_introspection_functions()
    server.register_instance(adaptador)
    print(f"Server OK. Escutando em {HOST}:{PORT}")
    server.serve_forever()
if __name__ == "__main__":
    main()