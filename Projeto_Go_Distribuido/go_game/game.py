from .board import Board, EMPTY, BLACK, WHITE
from . import rules
import threading

class Game:
    def __init__(self, size=9):
        self.board = Board(size)
        self.current_player = BLACK
        self.last_move_passed = False
        self.game_over = False
        self.captured_by = {BLACK: 0, WHITE: 0} # Chaves são int (1 e 2)
        self._last_board_state = None
        
        # Adiciona um Lock para segurança
        self.lock = threading.Lock()
        
        # Adiciona um Evento para o Host esperar o Cliente
        self.player_2_joined_event = threading.Event()

    def register_player_2(self):
        """
        Método RPC que o Jogador 2 (Cliente) chama
        para avisar o Host que ele entrou.
        """
        self.player_2_joined_event.set() # Libera o Host
        return True

    def wait_for_player_2(self):
        """
        Método que o Jogador 1 (Host) chama localmente
        para bloquear até o Jogador 2 chamar register_player_2().
        """
        print("Aguardando o Jogador 2 se conectar...")
        self.player_2_joined_event.wait() # Trava aqui
        print("Jogador 2 conectado! O jogo pode começar.")
        return True

    def get_board_state(self):
        return str(self.board)

    def get_current_player(self):
        return self.current_player

    def get_captured_count(self):
        """
        Retorna a contagem de capturas com chaves string,
        pois o XML-RPC não suporta chaves int em dicionários.
        """
        # Converte {1: 0, 2: 0} em {"1": 0, "2": 0}
        return {str(k): v for k, v in self.captured_by.items()}

    def switch_player(self):
        # Este método é interno, já protegido pelo lock de quem o chamou
        self.current_player = WHITE if self.current_player == BLACK else BLACK

    def pass_turn(self):
        """
        O jogador atual passa a vez.
        """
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
        """
        Tenta realizar uma jogada na posição (x, y).
        """
        with self.lock:
            if self.game_over:
                return False, "O jogo já terminou."

            # Validação de regras
            if not rules.is_valid_move(self.board, x, y, self.current_player):
                return False, "Jogada inválida (Posição ocupada, suicídio ou fora do tabuleiro)."
            
            current_grid_state = str(self.board.grid)
            
            self.board.place_stone(x, y, self.current_player)
            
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

    # --- MÉTODO ADICIONADO PARA CORREÇÃO ---
    def get_game_over_status(self):
        """
        Retorna o estado de 'game_over' (True/False).
        Isto é usado em vez de aceder ao atributo .game_over
        diretamente via RPC.
        """
        return self.game_over