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
    
    return True

# --- NOVO: LÓGICA DE CONTAGEM DE TERRITÓRIO ---

def _find_empty_region(board, x, y, visited_empty_points):
    """
    Usa 'flood-fill' para encontrar uma região de pontos vazios
    e as cores das pedras que a rodeiam.
    """
    region_points = set()
    stack = [(x, y)]
    borders_black = False
    borders_white = False

    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in region_points or (cx, cy) in visited_empty_points:
            continue
        
        region_points.add((cx, cy))

        # Verifica os vizinhos
        for nx, ny in board.get_neighbors(cx, cy):
            neighbor_state = board.get_position(nx, ny)
            
            if neighbor_state == EMPTY:
                if (nx, ny) not in region_points and (nx, ny) not in visited_empty_points:
                    stack.append((nx, ny))
            elif neighbor_state == BLACK:
                borders_black = True
            elif neighbor_state == WHITE:
                borders_white = True
                
    return region_points, borders_black, borders_white

def calculate_territory(board):
    """
    Calcula o território para ambos os jogadores.
    """
    visited_empty_points = set()
    territory = {BLACK: 0, WHITE: 0}

    for y in range(board.size):
        for x in range(board.size):
            if board.get_position(x, y) == EMPTY and (x, y) not in visited_empty_points:
                
                region, borders_b, borders_w = _find_empty_region(board, x, y, visited_empty_points)
                
                visited_empty_points.update(region)
                
                # Se a região só toca o Preto, é território do Preto
                if borders_b and not borders_w:
                    territory[BLACK] += len(region)
                # Se a região só toca o Branco, é território do Branco
                elif borders_w and not borders_b:
                    territory[WHITE] += len(region)
                # Se tocar ambos (ou nenhum), é neutro (dame)
                
    return territory