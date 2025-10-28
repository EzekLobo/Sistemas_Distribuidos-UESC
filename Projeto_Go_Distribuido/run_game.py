from go_game.game import Game
from go_game import network
from go_game.board import BLACK, WHITE
import sys
import time
import os

# Constantes
HOST = '127.0.0.1' # Mude para o IP do Host se for em máquinas diferentes
PORT = 8000
PLAYER_NAMES = {BLACK: "Preto (X)", WHITE: "Branco (O)"}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_game_loop(game_proxy, my_role):
    """
    Roda o loop principal do jogo.
    'game_proxy' é o objeto do jogo (local ou remoto via RPC).
    'my_role' é a cor deste jogador (BLACK ou WHITE).
    """
    
    while True:
        try:
            # 1. Busca o estado atual do jogo
            current_player = game_proxy.get_current_player()
            board_str = game_proxy.get_board_state()
            captured = game_proxy.get_captured_count()
            
            # Acessa o 'game_over' através de um MÉTODO
            if game_proxy.get_game_over_status():
                clear_screen()
                print(board_str)
                print("--- JOGO ENCERRADO ---")
                print("Dois jogadores passaram a vez.")
                break

            # 2. Limpa a tela e mostra o estado
            clear_screen()
            print("--- Jogo de Go Distribuído (RPC) ---")
            print(f"Você é: {PLAYER_NAMES[my_role]}")
            print(board_str)
            print(f"Capturadas: Preto (X): {captured[str(BLACK)]} | Branco (O): {captured[str(WHITE)]}")
            print("-" * 30)

            # 3. Verifica se é a vez deste jogador
            if current_player == my_role:
                print(f"É a sua vez, {PLAYER_NAMES[my_role]}.")
                
                # --- CORREÇÃO DA ORDEM DE INPUT ---
                action = input("Digite sua jogada (linha coluna, ex: '4 5') ou 'p' para passar: ").strip().lower()

                if action == 'p':
                    # Chama o método 'pass_turn' (local ou remotamente)
                    success, msg = game_proxy.pass_turn()
                    print(msg)
                else:
                    try:
                        # Lê como 'linha' e 'coluna'
                        linha, coluna = map(int, action.split())
                        
                        # Chama o método 'make_move' na ordem correta (coluna, linha)
                        success, msg = game_proxy.make_move(coluna, linha)
                        print(msg) 
                    except ValueError:
                        print("Entrada inválida. Use o formato 'linha coluna' (ex: 4 5) ou 'p'.")
                    except Exception as e:
                        print(f"Erro ao processar jogada: {e}")
            
            else:
                # 4. Se não for a vez, apenas aguarda
                print(f"Aguardando a jogada do oponente ({PLAYER_NAMES[current_player]}...)")
                time.sleep(2) 

        except KeyboardInterrupt:
            print("\nJogo interrompido. Saindo...")
            sys.exit(0)
        except Exception as e:
            print(f"\nERRO DE REDE: Conexão com o oponente perdida.")
            print(f"Detalhe: {e}")
            sys.exit(1)


if __name__ == "__main__":
    
    game_proxy = None
    my_role = None

    print(f"Tentando conectar ao servidor em {HOST}:{PORT}...")
    
    # 1. TENTA SE CONECTAR COMO CLIENTE
    game_proxy = network.get_client_proxy(HOST, PORT)

    if game_proxy is None:
        # --- LÓGICA DO HOST (JOGADOR 1 - PRETO) ---
        # Conexão falhou, então EU sou o Host.
        print("Nenhum servidor encontrado. Iniciando como Host (Jogador 1 - Preto)...")
        my_role = BLACK
        
        # Cria a instância local do jogo
        local_game = Game()
        
        # Define o 'proxy' como o próprio objeto local
        game_proxy = local_game
        
        # Inicia o servidor RPC em uma thread de background
        if not network.start_server(local_game, '0.0.0.0', PORT):
            print("Falha crítica ao iniciar o servidor. Saindo.")
            sys.exit(1)
            
        # Bloqueia (espera) até o Jogador 2 conectar
        local_game.wait_for_player_2()

    else:
        # --- LÓGICA DO CLIENTE (JOGADOR 2 - BRANCO) ---
        # Conexão bem-sucedida, EU sou o Cliente.
        print("✅ Conectado ao Host! Você é o Jogador 2 (Branco).")
        my_role = WHITE
        
        # Avisa ao Host que você entrou
        try:
            game_proxy.register_player_2()
        except Exception as e:
            print(f"Erro ao se registrar com o Host: {e}")
            sys.exit(1)

    # 3. Inicia o loop principal do jogo (seja Host ou Cliente)
    main_game_loop(game_proxy, my_role)