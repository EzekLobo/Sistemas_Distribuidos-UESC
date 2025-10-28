# go_game/board.py

# --- CONSTANTES GLOBAIS ---
EMPTY = 0
BLACK = 1
WHITE = 2

class Board:
    def __init__(self, size=9):
        self.size = size
        self.grid = [[EMPTY for _ in range(size)] for _ in range(size)]

    def is_on_board(self, x, y):
        return 0 <= x < self.size and 0 <= y < self.size

    def place_stone(self, x, y, player):
        if self.is_on_board(x, y):
            self.grid[y][x] = player
        else:
            raise ValueError(f"Coordenadas ({x}, {y}) fora do tabuleiro.")

    def remove_stone(self, x, y):
        if self.is_on_board(x, y):
            self.grid[y][x] = EMPTY

    def get_position(self, x, y):
        if self.is_on_board(x, y):
            return self.grid[y][x]
        return None

    def get_neighbors(self, x, y):
        neighbors = []
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self.is_on_board(nx, ny):
                neighbors.append((nx, ny))
        return neighbors

    def __str__(self):
        symbols = {EMPTY: '.', BLACK: 'X', WHITE: 'O'}
        board_str = "  " + " ".join(str(i) for i in range(self.size)) + "\n"
        for y in range(self.size):
            board_str += str(y) + " "
            board_str += " ".join(symbols.get(self.grid[y][x], '?') for x in range(self.size))
            board_str += "\n"
        return board_str