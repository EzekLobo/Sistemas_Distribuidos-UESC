# Importa as constantes e a classe Board do nosso outro arquivo
from .board import Board, EMPTY, BLACK, WHITE

def _find_group(board, x, y):
    """
    Função auxiliar para encontrar todas as pedras conectadas
    (um 'grupo') a partir de uma posição (x, y).
    
    Usa um algoritmo de busca (Busca em Profundidade - DFS).
    
    Retorna:
    - Um 'set' de tuplas (x, y) contendo todas as pedras do grupo.
    - Um 'set' de tuplas (x, y) contendo todas as liberdades (espaços
      vazios adjacentes) desse grupo.
    """
    
    player_color = board.get_position(x, y)
    if player_color == EMPTY:
        return set(), set()

    group = set()
    liberties = set()
    stack = [(x, y)]  # Pilha para o DFS
    visited = set()   # Para evitar loops e re-processamento

    while stack:
        cx, cy = stack.pop() # Posição atual (current_x, current_y)

        if (cx, cy) in visited:
            continue
        visited.add((cx, cy))

        # Verifica a posição no tabuleiro
        pos_state = board.get_position(cx, cy)

        if pos_state == EMPTY:
            # É uma liberdade, adiciona ao set de liberdades
            liberties.add((cx, cy))
        elif pos_state == player_color:
            # É parte do grupo, adiciona ao grupo
            group.add((cx, cy))
            # Adiciona todos os vizinhos à pilha para serem verificados
            for nx, ny in board.get_neighbors(cx, cy):
                if (nx, ny) not in visited:
                    stack.append((nx, ny))
        # Se for a cor do oponente, não faz nada (é a borda do grupo)
    
    return group, liberties

def get_liberties(board, x, y):
    """
    Função pública simples que retorna o NÚMERO de liberdades
    de um grupo na posição (x, y).
    """
    group, liberties = _find_group(board, x, y)
    return len(liberties)

def find_captures(board, last_move_x, last_move_y, player):
    """
    Verifica se a última jogada em (last_move_x, last_move_y)
    pelo 'player' resultou na captura de algum grupo oponente.
    
    Retorna:
    - Um 'set' de tuplas (x, y) com todas as pedras oponentes
      que foram capturadas.
    """
    
    captured_stones = set()
    opponent_color = WHITE if player == BLACK else BLACK

    # Itera sobre os vizinhos da pedra que acabou de ser colocada
    for nx, ny in board.get_neighbors(last_move_x, last_move_y):
        
        # Se o vizinho for uma pedra do oponente...
        if board.get_position(nx, ny) == opponent_color:
            
            # ...encontra o grupo e as liberdades DESSE grupo oponente
            group, liberties = _find_group(board, nx, ny)
            
            # Se o grupo oponente não tem mais liberdades,
            # ele foi capturado.
            if len(liberties) == 0:
                captured_stones.update(group) # Adiciona todo o grupo à lista
                
    return captured_stones

def is_suicide(board, x, y, player):
    """
    Verifica se uma jogada em (x, y) é suicídio.
    Uma jogada é suicídio se:
    1. A posição (x, y) está vazia.
    2. Colocar a pedra em (x, y) faz com que o novo grupo
       tenha 0 liberdades.
    3. E essa mesma jogada NÃO captura nenhum grupo oponente
       (capturar é permitido, mesmo que resulte em 0 liberdades
        temporariamente).
    """
    if board.get_position(x, y) != EMPTY:
        return False # Não é suicídio, é apenas inválido (espaço ocupado)

    # Simula a jogada
    board.place_stone(x, y, player)

    # Verifica se a jogada captura alguém
    captures = find_captures(board, x, y, player)
    
    # Se capturou, NÃO é suicídio
    if captures:
        board.remove_stone(x, y) # Desfaz a simulação
        return False
        
    # Se não capturou, verifica as liberdades do grupo da
    # pedra que acabamos de colocar
    liberties = get_liberties(board, x, y)
    
    board.remove_stone(x, y) # Desfaz a simulação
    
    # É suicídio se, e somente se, não captura ninguém E
    # termina com 0 liberdades.
    return liberties == 0

def is_valid_move(board, x, y, player):
    """
    Verificação de alto nível para uma jogada.
    Por enquanto, verifica apenas:
    1. Está dentro do tabuleiro?
    2. A posição está vazia?
    3. Não é uma jogada de suicídio?
    
    (Ainda falta implementar a regra do 'Ko')
    """
    if not board.is_on_board(x, y):
        # print("Jogada inválida: Fora do tabuleiro.")
        return False
        
    if board.get_position(x, y) != EMPTY:
        # print("Jogada inválida: Posição ocupada.")
        return False
        
    if is_suicide(board, x, y, player):
        # print("Jogada inválida: Suicídio.")
        return False
        
    # TODO: Implementar verificação da regra do 'Ko'
    # (requer salvar o estado anterior do tabuleiro)
        
    return True