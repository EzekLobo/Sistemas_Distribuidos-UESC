# go_game/game.py

import threading
from .board import Board, EMPTY, BLACK, WHITE
from . import rules # Importa o módulo de regras

class Game:
    def __init__(self, size=9):
        self.board = Board(size) # O Jogo "TEM UM" Tabuleiro
        self.current_player = BLACK
        self.last_move_passed = False
        self.game_over = False
        self.captured_by = {BLACK: 0, WHITE: 0}
        self._last_board_state = None
        self.lock = threading.Lock()
        self.player_2_joined_event = threading.Event()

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

    def switch_player(self):
        self.current_player = WHITE if self.current_player == BLACK else BLACK

    # --- Métodos de Ação (com Lock) ---
    def pass_turn(self):
        with self.lock:
            if self.game_over:
                return False, "O jogo já terminou."
            if self.last_move_passed:
                self.game_over = True
                return True, "Ambos os jogadores passaram. Jogo encerrado."
            self.last_move_passed = True
            self.switch_player()
            return True, "Jogador passou a vez."

    def make_move(self, x, y):
        with self.lock:
            if self.game_over:
                return False, "O jogo já terminou."

            # Validação (agora chama 'rules.is_valid_move')
            if not rules.is_valid_move(self.board, x, y, self.current_player):
                return False, "Jogada inválida (Posição ocupada, suicídio ou fora do tabuleiro)."
            
            current_grid_state = str(self.board.grid)
            
            self.board.place_stone(x, y, self.current_player)
            
            # Captura (agora chama 'rules.find_captures')
            captures = rules.find_captures(self.board, x, y, self.current_player)
            num_captures = len(captures)
            
            if num_captures > 0:
                self.captured_by[self.current_player] += num_captures
                for cx, cy in captures:
                    self.board.remove_stone(cx, cy)
            
            new_grid_state = str(self.board.grid)
            if new_grid_state == self._last_board_state:
                self.board.grid = eval(current_grid_state) 
                self.captured_by[self.current_player] -= num_captures
                return False, "Jogada inválida (Regra do Ko)."
                
            self._last_board_state = current_grid_state
            self.switch_player()
            self.last_move_passed = False
            return True, f"Jogada realizada. {num_captures} pedras capturadas."