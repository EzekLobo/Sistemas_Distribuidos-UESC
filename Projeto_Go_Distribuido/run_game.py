import sys
import time
import os

# Importa as classes e funções dos nossos módulos
from go_game.game import Game
from go_game import network
from go_game.board import BLACK, WHITE

# --- Constantes do Jogo ---
HOST = '127.0.0.1'
PORT = 8000
PLAYER_NAMES = {BLACK: "Preto (X)", WHITE: "Branco (O)"}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_game_loop(game_proxy, my_role):
    while True:
        try:
            current_player = game_proxy.get_current_player()
            board_str = game_proxy.get_board_state()
            captured = game_proxy.get_captured_count()
            
            if game_proxy.get_game_over_status():
                # --- Alterado: Mostrar Pontuação Final ---
                clear_screen()
                print(board_str)
                print("--- JOGO ENCERRADO ---")
                print("Dois jogadores passaram a vez.")
                
                # Busca a pontuação final
                final_score = game_proxy.get_final_score()
                winner_msg = game_proxy.get_winner_message()
                
                print("\n" + ("-" * 30))
                print("Pontuação Final (Território + Capturas):")
                print(f"Preto (X): {final_score[str(BLACK)]}")
                print(f"Branco (O): {final_score[str(WHITE)]}")
                print("\n" + winner_msg)
                print("-" * 30)
                # --- Fim da alteração ---
                break

            clear_screen()
            print("--- Jogo de Go Distribuído (RPC) ---")
            print(f"Você é: {PLAYER_NAMES[my_role]}")
            print(board_str)
            print(f"Capturadas: Preto (X): {captured[str(BLACK)]} | Branco (O): {captured[str(WHITE)]}")
            print("-" * 30)

            if current_player == my_role:
                print(f"É a sua vez, {PLAYER_NAMES[my_role]}.")
                action = input("Digite sua jogada (linha coluna, ex: '4 5') ou 'p' para passar: ").strip().lower()

                if action == 'p':
                    success, msg = game_proxy.pass_turn()
                    print(msg)
                else:
                    try:
                        linha, coluna = map(int, action.split())
                        success, msg = game_proxy.make_move(coluna, linha)
                        print(msg) 
                    except ValueError:
                        print("Entrada inválida. Use o formato 'linha coluna' (ex: 4 5) ou 'p'.")
                    except Exception as e:
                        print(f"Erro ao processar jogada: {e}")
            
            else:
                print(f"Aguardando a jogada do oponente ({PLAYER_NAMES[current_player]}...)")
                time.sleep(2) 

        except KeyboardInterrupt:
            print("\nJogo interrompido. Saindo...")
            sys.exit(0)
        except Exception as e:
            print(f"\nERRO DE REDE: Conexão com o oponente perdida.")
            print(f"Detalhe: {e}")
            sys.exit(1)


# --- PONTO DE ENTRADA PRINCIPAL ---
if __name__ == "__main__":
    
    game_proxy = None
    my_role = None

    print(f"Tentando conectar ao servidor em {HOST}:{PORT}...")
    
    game_proxy = network.get_client_proxy(HOST, PORT) 

    if game_proxy is None:
        # --- LÓGICA DO HOST ---
        print("Nenhum servidor encontrado. Iniciando como Host (Jogador 1 - Preto)...")
        my_role = BLACK
        local_game = Game() 
        game_proxy = local_game
        
        if not network.start_server(local_game, '0.0.0.0', PORT):
            print("Falha crítica ao iniciar o servidor. Saindo.")
            sys.exit(1)
            
        local_game.wait_for_player_2()
    else:
        # --- LÓGICA DO CLIENTE ---
        print("Conectado ao Host! Você é o Jogador 2 (Branco).")
        my_role = WHITE
        try:
            game_proxy.register_player_2()
        except Exception as e:
            print(f"Erro ao se registrar com o Host: {e}")
            sys.exit(1)

    main_game_loop(game_proxy, my_role)