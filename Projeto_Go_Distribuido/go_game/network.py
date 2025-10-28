# go_game/network.py

import threading
import socket
from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy

DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 8000

def start_server(game_object, host=DEFAULT_HOST, port=DEFAULT_PORT):
    try:
        server = SimpleXMLRPCServer(
            (host, port), 
            logRequests=False,
            allow_none=True
        )
        server.register_instance(game_object)
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.daemon = True
        server_thread.start()
        print(f"--- Servidor RPC iniciado em background na porta {port} ---")
        return True
    except Exception as e:
        print(f"ERRO DE REDE: Não foi possível iniciar o servidor: {e}")
        return False

def get_client_proxy(host=DEFAULT_HOST, port=DEFAULT_PORT):
    uri = f"http://{host}:{port}"
    try:
        proxy = ServerProxy(uri, allow_none=True, verbose=False)
        proxy.get_current_player() # Teste de conexão
        return proxy
    except (ConnectionRefusedError, socket.error, socket.timeout):
        return None
    except Exception as e:
        print(f"Erro de RPC ao tentar conectar: {e}")
        return None