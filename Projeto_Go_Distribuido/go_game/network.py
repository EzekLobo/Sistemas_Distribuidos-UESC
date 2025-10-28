from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy
import threading
import socket # Para capturar erros de conexão

DEFAULT_HOST = '127.0.0.1' # Conexões só nesta máquina (para testes)
DEFAULT_PORT = 8000

def start_server(game_object, host=DEFAULT_HOST, port=DEFAULT_PORT):
    """
    Inicia um servidor XML-RPC em uma thread separada para
    expor o 'game_object' na rede.
    """
    try:
        server = SimpleXMLRPCServer(
            (host, port), 
            logRequests=False,
            allow_none=True
        )
        server.register_instance(game_object)
        
        # Inicia o servidor em uma thread para não bloquear o Host
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.daemon = True  # Fecha a thread se o programa principal sair
        server_thread.start()
        
        print(f"--- Servidor RPC iniciado em background na porta {port} ---")
        return True
        
    except Exception as e:
        print(f"ERRO DE REDE: Não foi possível iniciar o servidor: {e}")
        return False

def get_client_proxy(host=DEFAULT_HOST, port=DEFAULT_PORT):
    """
    TENTA se conectar a um servidor RPC.
    Retorna o 'proxy' em caso de sucesso.
    Retorna 'None' em caso de falha de conexão.
    """
    uri = f"http://{host}:{port}"
    try:
        proxy = ServerProxy(uri, allow_none=True, verbose=False)
        
        # Teste de conexão rápido para ver se há alguém
        proxy.get_current_player() 
        
        return proxy # Sucesso!
        
    except (ConnectionRefusedError, socket.error, socket.timeout):
        # Erro esperado se o servidor não estiver online.
        return None
    except Exception as e:
        # Outro erro
        print(f"Erro de RPC ao tentar conectar: {e}")
        return None