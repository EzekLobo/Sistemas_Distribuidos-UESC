# Constantes para representar as peças no tabuleiro
EMPTY = 0
BLACK = 1
WHITE = 2

class Board:
    def __init__(self, size=9):
        """
        Inicializa o tabuleiro.
        :param size: A dimensão do tabuleiro (padrão 9 para 9x9).
        """
        self.size = size
        # Cria um grid 2D (lista de listas) preenchido com 'EMPTY'
        self.grid = [[EMPTY for _ in range(size)] for _ in range(size)]

    def is_on_board(self, x, y):
        """
        Verifica se uma coordenada (x, y) está dentro dos limites do tabuleiro.
        """
        return 0 <= x < self.size and 0 <= y < self.size

    def place_stone(self, x, y, player):
        """
        Coloca uma pedra 'player' (BLACK ou WHITE) na posição (x, y).
        
        Importante: Esta função NÃO checa a validade da jogada (ex: se
        o espaço está ocupado ou se é suicídio). Ela apenas executa
        a ação de colocar a pedra. A lógica de regras virá depois.
        """
        if self.is_on_board(x, y):
            self.grid[y][x] = player
        else:
            # Isso ajuda a encontrar bugs caso tentemos jogar fora do tabuleiro
            raise ValueError(f"Coordenadas ({x}, {y}) fora do tabuleiro.")

    def remove_stone(self, x, y):
        """
        Remove uma pedra da posição (x, y) (usado para capturas),
        setando a posição para EMPTY.
        """
        if self.is_on_board(x, y):
            self.grid[y][x] = EMPTY

    def get_position(self, x, y):
        """
        Retorna o estado de uma posição (EMPTY, BLACK, ou WHITE).
        Retorna None se estiver fora do tabuleiro.
        """
        if self.is_on_board(x, y):
            return self.grid[y][x]
        return None

    def get_neighbors(self, x, y):
        """
        Retorna uma lista de tuplas (nx, ny) com as coordenadas
        dos vizinhos válidos (adjacentes horizontal/vertical) de (x, y).
        """
        neighbors = []
        # Movimentos possíveis: (delta_x, delta_y)
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            
            # Adiciona à lista apenas se o vizinho estiver dentro do tabuleiro
            if self.is_on_board(nx, ny):
                neighbors.append((nx, ny))
        return neighbors

    def __str__(self):
        """
        Retorna uma representação amigável do tabuleiro em string
        para ser usada com print(). Essencial para testes.
        """
        # Caracteres para visualização no console
        symbols = {EMPTY: '.', BLACK: 'X', WHITE: 'O'}
        
        # Constrói o cabeçalho (0 1 2 3 ...)
        board_str = "  " + " ".join(str(i) for i in range(self.size)) + "\n"
        
        # Constrói cada linha (0 . . . X ...)
        for y in range(self.size):
            board_str += str(y) + " "
            board_str += " ".join(symbols.get(self.grid[y][x], '?') for x in range(self.size))
            board_str += "\n"
            
        return board_str