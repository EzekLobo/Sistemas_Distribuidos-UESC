
import threading
from .board import Board, EMPTY, BLACK, WHITE
from . import rules # Importa o módulo de regras

class Game:
    def __init__(self, size=9):
        self.board = Board(size) 
        self.current_player = BLACK
        self.last_move_passed = False
        self.game_over = False
        self.captured_by = {BLACK: 0, WHITE: 0}
        self.ko_state_to_check = None 
        self.lock = threading.Lock()
        self.player_2_joined_event = threading.Event()
        self.final_score = None
        self.winner_message = ""

        # --- NOVO: Adiciona a regra do Komi ---
        self.komi = 6.5
        # --- Fim do Novo ---


    # --- Métodos de Rede ---
    def register_player_2(self):
        self.player_2_joined_event.set()
        return True

    def wait_for_player_2(self):
        print("Aguardando o Jogador 2 se conectar...")
        self.player_2_joined_event.wait()
        print("Jogador 2 conectado! O jogo pode começar.")
        return True

    # --- Métodos de Estado (Getters) ---
    def get_board_state(self):
        return str(self.board)

    def get_current_player(self):
        return self.current_player

    def get_captured_count(self):
        return {str(k): v for k, v in self.captured_by.items()}

    def get_game_over_status(self):
        return self.game_over
        
    def get_final_score(self):
        """Retorna a pontuação final (string-keyed) para o RPC."""
        if self.final_score:
            return {str(k): v for k, v in self.final_score.items()}
        return {str(BLACK): 0, str(WHITE): 0}
        
    def get_winner_message(self):
        """Retorna a mensagem de vencedor para o RPC."""
        return self.winner_message

    def switch_player(self):
        self.current_player = WHITE if self.current_player == BLACK else BLACK

    # --- Métodos de Ação (com Lock) ---
    def pass_turn(self):
        with self.lock:
            if self.game_over:
                return False, "O jogo já terminou."
            
            if self.last_move_passed:
                self.game_over = True
                
                # --- Alterado: Cálculo de Pontuação ---
                territory = rules.calculate_territory(self.board)
                
                score_black = territory[BLACK] + self.captured_by[BLACK]
                score_white = territory[WHITE] + self.captured_by[WHITE] + self.komi # <-- KOMI APLICADO AQUI
                
                self.final_score = {
                    BLACK: score_black,
                    WHITE: score_white
                }
                
                # Determina o vencedor
                if self.final_score[BLACK] > self.final_score[WHITE]:
                    self.winner_message = f"Vencedor: Preto (X) por {self.final_score[BLACK] - self.final_score[WHITE]} pontos!"
                else:
                    # Como o Branco tem 6.5, o empate é impossível
                    self.winner_message = f"Vencedor: Branco (O) por {self.final_score[WHITE] - self.final_score[BLACK]} pontos!"
                # --- Fim da alteração ---
                
                return True, "Ambos os jogadores passaram. Jogo encerrado."
            
            self.last_move_passed = True
            self.switch_player()
            return True, "Jogador passou a vez."

    def make_move(self, x, y):
        with self.lock:
            if self.game_over:
                return False, "O jogo já terminou."

            if not rules.is_valid_move(self.board, x, y, self.current_player):
                return False, "Jogada inválida (Posição ocupada, suicídio ou fora do tabuleiro)."
            
            state_before_move = str(self.board.grid)
            
            self.board.place_stone(x, y, self.current_player)
            
            captures = rules.find_captures(self.board, x, y, self.current_player)
            num_captures = len(captures)
            
            if num_captures > 0:
                self.captured_by[self.current_player] += num_captures
                for cx, cy in captures:
                    self.board.remove_stone(cx, cy)
            
            state_after_move = str(self.board.grid)
            
            if state_after_move == self.ko_state_to_check:
                self.board.grid = eval(state_before_move) 
                self.captured_by[self.current_player] -= num_captures 
                return False, "Jogada inválida (Regra do Ko)."
            
            if num_captures == 1:
                self.ko_state_to_check = state_before_move
            else:
                self.ko_state_to_check = None 
                
            self.switch_player()
            self.last_move_passed = False
            return True, f"Jogada realizada. {num_captures} pedras capturadas."