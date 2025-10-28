# go_game/rules.py

from .board import EMPTY, BLACK, WHITE

def _find_group(board, x, y):
    """
    Função auxiliar para encontrar o grupo e liberdades
    a partir de (x, y).
    """
    player_color = board.get_position(x, y)
    if player_color == EMPTY:
        return set(), set()
    
    group = set()
    liberties = set()
    stack = [(x, y)]
    visited = set()

    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in visited:
            continue
        visited.add((cx, cy))

        pos_state = board.get_position(cx, cy)

        if pos_state == EMPTY:
            liberties.add((cx, cy))
        elif pos_state == player_color:
            group.add((cx, cy))
            for nx, ny in board.get_neighbors(cx, cy):
                if (nx, ny) not in visited:
                    stack.append((nx, ny))
    return group, liberties

def get_liberties(board, x, y):
    """Retorna o NÚMERO de liberdades do grupo em (x, y)"""
    group, liberties = _find_group(board, x, y)
    return len(liberties)

def find_captures(board, last_move_x, last_move_y, player):
    """Verifica se a jogada capturou grupos oponentes."""
    captured_stones = set()
    opponent_color = WHITE if player == BLACK else BLACK

    for nx, ny in board.get_neighbors(last_move_x, last_move_y):
        if board.get_position(nx, ny) == opponent_color:
            group, liberties = _find_group(board, nx, ny)
            if len(liberties) == 0:
                captured_stones.update(group)
    return captured_stones

def is_suicide(board, x, y, player):
    """Verifica se uma jogada é suicídio."""
    if board.get_position(x, y) != EMPTY:
        return False

    # Simula a jogada
    board.place_stone(x, y, player)
    captures = find_captures(board, x, y, player)
    
    if captures:
        board.remove_stone(x, y) # Desfaz
        return False
        
    liberties = get_liberties(board, x, y)
    board.remove_stone(x, y) # Desfaz
    return liberties == 0

def is_valid_move(board, x, y, player):
    """Verificação completa de validade da jogada."""
    if not board.is_on_board(x, y):
        return False
    if board.get_position(x, y) != EMPTY:
        return False
    if is_suicide(board, x, y, player):
        return False
    
    # TODO: Implementar verificação da regra do 'Ko'
    return True