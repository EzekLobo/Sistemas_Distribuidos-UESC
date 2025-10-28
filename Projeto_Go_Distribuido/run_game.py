from go_game.game import Game
from go_game import network
from go_game.board import BLACK, WHITE
import sys
import time
import os

# Constantes para os nomes dos jogadores
PLAYER_NAMES = {BLACK: "Preto (X)", WHITE: "Branco (O)"}

def clear_screen():
    """Limpa o console para redesenhar o tabuleiro."""
    # 'nt' é Windows, 'posix' é Linux/macOS
    os.system('cls' if os.name == 'nt' else 'clear')

def main_game_loop(game_proxy, my_role):
    """
    Roda o loop principal do jogo.
    'game_proxy' é o objeto do jogo (local ou remoto via RPC).
    'my_role' é a cor deste jogador (BLACK ou WHITE).
    """
    
    while True:
        try:
            # 1. Busca o estado atual do jogo pela rede
            # (ou localmente, se for o host)
            current_player = game_proxy.get_current_player()
            board_str = game_proxy.get_board_state()
            captured = game_proxy.get_captured_count()
            
            # Checa se o jogo acabou (o atributo é exposto via RPC)
            if game_proxy.game_over:
                clear_screen()
                print(board_str)
                print("--- JOGO ENCERRADO ---")
                print("Dois jogadores passaram a vez.")
                # TODO: Adicionar lógica de contagem de pontos aqui
                break

            # 2. Limpa a tela e mostra o estado
            clear_screen()
            print("--- Jogo de Go Distribuído ---")
            print(f"Você é: {PLAYER_NAMES[my_role]}")
            print(board_str)
            print(f"Capturadas: Preto (X): {captured[BLACK]} | Branco (O): {captured[WHITE]}")
            print("-" * 30)

            # 3. Verifica se é a vez deste jogador
            if current_player == my_role:
                print(f"É a sua vez, {PLAYER_NAMES[my_role]}.")
                action = input("Digite sua jogada (ex: '4 5') ou 'p' para passar: ").strip().lower()

                if action == 'p':
                    # Jogador local decidiu passar
                    success, msg = game_proxy.pass_turn()
                    print(msg)
                else:
                    # Jogador local tentou uma jogada
                    try:
                        x, y = map(int, action.split())
                        success, msg = game_proxy.make_move(x, y)
                        print(msg) # Imprime o resultado (ex: "Jogada inválida")
                    except ValueError:
                        print("Entrada inválida. Use o formato 'x y' (ex: 4 5) ou 'p'.")
                    except Exception as e:
                        # Captura erros de RPC (ex: conexão perdida)
                        print(f"Erro ao processar jogada: {e}")
            
            else:
                # 4. Se não for a vez, apenas aguarda
                print(f"Aguardando a jogada do oponente ({PLAYER_NAMES[current_player]}...)")
                # Pausa para não sobrecarregar a rede com pedidos
                time.sleep(2) 

        except KeyboardInterrupt:
            print("\nJogo interrompido. Saindo...")
            sys.exit(0)
        except Exception as e:
            # Erro geral de conexão
            print(f"\nERRO DE REDE: Conexão com o oponente perdida.")
            print(f"Detalhe: {e}")
            print("Encerrando o jogo.")
            sys.exit(1)


if __name__ == "__main__":
    
    # 1. Objeto 'game' (proxy) e 'my_role' (cor)
    game_proxy = None
    my_role = None

    # 2. Pergunta ao usuário se ele é Host ou Cliente
    while True:
        choice = input("Você quer (h)ospedar [Host] ou (c)onectar [Cliente]? ").strip().lower()
        
        if choice == 'h':
            # -- LÓGICA DO HOST (JOGADOR 1 - PRETO) --
            print("Iniciando como Host (Jogador 1 - Preto)...")
            local_game = Game() # Cria a instância real do jogo
            
            # Inicia o servidor RPC em outra thread
            if not network.start_server(local_game):
                # Erro (ex: porta já em uso)
                sys.exit(1) # Mensagem de erro já foi impressa por start_server

            game_proxy = local_game # Host joga diretamente no objeto local
            my_role = BLACK
            break

        elif choice == 'c':
            # -- LÓGICA DO CLIENTE (JOGADOR 2 - BRANCO) --
            print("Iniciando como Cliente (Jogador 2 - Branco)...")
            host_ip = input("Digite o endereço IP do Host: ").strip()
            
            # Tenta se conectar ao servidor RPC
            game_proxy = network.get_client_proxy(host_ip)
            
            if game_proxy is None:
                # Erro (ex: conexão recusada, IP errado)
                sys.exit(1) # Mensagem de erro já foi impressa por get_client_proxy
            
            my_role = WHITE
            break
        else:
            print("Escolha inválida. Digite 'h' ou 'c'.")

    # 3. Inicia o loop principal do jogo
    main_game_loop(game_proxy, my_role)