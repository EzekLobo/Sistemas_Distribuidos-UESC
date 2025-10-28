from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy
import threading

DEFAULT_PORT = 8000  # Porta padrão para a conexão

def start_server(game_object, host='0.0.0.0', port=DEFAULT_PORT):
    """
    Inicia um servidor XML-RPC em uma thread separada para
    expor o 'game_object' na rede.
    
    Usar '0.0.0.0' como host permite conexões de qualquer
    máquina na rede, não apenas 'localhost'.
    """
    try:
        # 1. Cria o servidor RPC
        server = SimpleXMLRPCServer(
            (host, port), 
            logRequests=False,  # Desliga os logs para um console limpo
            allow_none=True     # Permite que os métodos retornem None
        )
        
        # 2. Registra a instância do jogo
        # Todos os métodos públicos de 'game_object' (ex: make_move,
        # get_board_state, get_current_player) se tornam
        # acessíveis para os clientes RPC.
        server.register_instance(game_object)
        
        # 3. Inicia o servidor em uma thread
        # Isso é CRUCIAL para que o servidor rode em segundo plano
        # e não trave o jogo do Jogador 1 (Host).
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.daemon = True  # Faz a thread fechar junto com o programa
        server_thread.start()
        
        print(f"--- Servidor Go iniciado ---")
        print(f"O Jogador 2 (Branco) pode se conectar ao seu IP na porta {port}")
        print("(Para testes na mesma máquina, use o IP 127.0.0.1)")
        print("Aguardando conexão...")
        return True
        
    except OSError as e:
        # Erro comum: "Address already in use"
        print(f"ERRO DE REDE: Não foi possível iniciar o servidor.")
        print(f"Causa: {e}")
        print(f"A porta {port} já está em uso por outro programa?")
        return False
    except Exception as e:
        print(f"ERRO DE REDE inesperado: {e}")
        return False

def get_client_proxy(host, port=DEFAULT_PORT):
    """
    Tenta se conectar a um servidor RPC (o host) e retorna um "proxy"
    para o objeto de jogo remoto.
    
    O 'proxy' se comporta como o objeto 'Game' original, mas
    as chamadas de método são executadas na máquina do servidor.
    """
    uri = f"http://{host}:{port}"
    print(f"Tentando conectar ao host (Jogador 1) em {uri}...")
    
    try:
        # 1. Cria o "proxy" do cliente
        proxy = ServerProxy(uri, allow_none=True, verbose=False)
        
        # 2. Teste de conexão
        # Tenta chamar um método simples (get_current_player)
        # para garantir que o servidor está lá e é o jogo certo.
        proxy.get_current_player() 
        
        print("Conectado com sucesso!")
        return proxy
        
    except ConnectionRefusedError:
        print(f"ERRO DE CONEXÃO: Ninguém respondeu em {uri}.")
        print("Verifique o IP do host e se o servidor dele está rodando.")
        return None
    except Exception as e:
        # Ex: xmlrpc.client.ProtocolError (se o servidor não for
        # um servidor XML-RPC válido)
        print(f"ERRO DE CONEXÃO inesperado: {e}")
        return None