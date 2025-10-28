from .board import Board, EMPTY, BLACK, WHITE
from . import rules

class Game:
    def __init__(self, size=9):
        """
        Inicializa o gerenciador do jogo.
        """
        self.board = Board(size)
        self.current_player = BLACK  # Preto sempre começa
        self.last_move_passed = False
        self.game_over = False
        self.captured_by = {BLACK: 0, WHITE: 0}
        
        # Para a regra do 'Ko' (simples):
        # Salva o estado do grid (como string) da jogada anterior.
        self._last_board_state = None 

    def get_board_state(self):
        """
        Retorna uma representação em string do tabuleiro.
        Isso é útil para enviar pela rede.
        """
        return str(self.board)

    def get_current_player(self):
        """
        Retorna o jogador da vez (BLACK ou WHITE).
        """
        return self.current_player

    def get_captured_count(self):
        """
        Retorna um dicionário com a contagem de pedras capturadas.
        Ex: {1: 0, 2: 0}
        """
        return self.captured_by

    def switch_player(self):
        """
        Troca o jogador da vez.
        """
        self.current_player = WHITE if self.current_player == BLACK else BLACK

    def pass_turn(self):
        """
        O jogador atual passa a vez.
        Se dois jogadores passarem em sequência, o jogo termina.
        """
        if self.game_over:
            return False, "O jogo já terminou."

        if self.last_move_passed:
            # Este é o segundo passe consecutivo. Fim de jogo.
            self.game_over = True
            return True, "Ambos os jogadores passaram. Jogo encerrado."
        
        self.last_move_passed = True
        self.switch_player()
        return True, "Jogador passou a vez."

    def make_move(self, x, y):
        """
        Tenta realizar uma jogada na posição (x, y) para o jogador atual.
        Este é o método principal que será chamado pela rede.
        
        Retorna: (sucesso, mensagem)
        Ex: (True, "Jogada realizada.")
        Ex: (False, "Posição ocupada.")
        """
        if self.game_over:
            return False, "O jogo já terminou."

        # 1. Validação de regras (do rules.py)
        if not rules.is_valid_move(self.board, x, y, self.current_player):
            return False, "Jogada inválida (Posição ocupada, suicídio ou fora do tabuleiro)."
        
        # 2. Simula a jogada para checar a regra do 'Ko'
        # Salva o estado atual para poder reverter se for 'Ko'
        current_grid_state = str(self.board.grid)
        
        # Coloca a pedra temporariamente
        self.board.place_stone(x, y, self.current_player)
        
        # 3. Processa capturas
        captures = rules.find_captures(self.board, x, y, self.current_player)
        num_captures = len(captures)
        
        if num_captures > 0:
            self.captured_by[self.current_player] += num_captures
            for cx, cy in captures:
                self.board.remove_stone(cx, cy)
        
        # 4. Checagem da regra do 'Ko'
        # A regra do 'Ko' proíbe que o tabuleiro *volte* ao
        # estado imediatamente anterior.
        new_grid_state = str(self.board.grid)
        if new_grid_state == self._last_board_state:
            # É uma jogada 'Ko'! Desfaz tudo.
            # Restaura o tabuleiro
            self.board.grid = eval(current_grid_state) 
            # Devolve as pedras capturadas
            self.captured_by[self.current_player] -= num_captures
            return False, "Jogada inválida (Regra do Ko)."
            
        # 5. Jogada é válida e não é 'Ko'. Confirma a jogada.
        self._last_board_state = current_grid_state # Salva o estado *antes* da jogada
        
        self.switch_player()
        self.last_move_passed = False # Reseta o contador de passe
        
        return True, f"Jogada realizada. {num_captures} pedras capturadas."