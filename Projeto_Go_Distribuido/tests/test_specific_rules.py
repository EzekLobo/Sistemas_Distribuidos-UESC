import unittest
import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from go_game.board import Board, EMPTY, BLACK, WHITE
from go_game.game import Game

class TestSpecificGoRules(unittest.TestCase):
    
    def setUp(self):
        """
        Esta função é chamada ANTES de CADA teste.
        """
        self.game = Game(9)
        self.board = self.game.board 

    def _setup_board(self, layout: str):
        """
        Helper para configurar o tabuleiro a partir de uma string.
        """
        layout = layout.strip().split('\n')
        for y, row in enumerate(layout):
            row = row.strip().split() 
            for x, char in enumerate(row):
                if char == 'X':
                    self.board.place_stone(x, y, BLACK)
                elif char == 'O':
                    self.board.place_stone(x, y, WHITE)

    # --- TESTES DE CAPTURA ---

    def test_capture_single_stone(self):
        """Testa a captura de uma única pedra oponente."""
        layout = """
        O .
        X .
        """
        self._setup_board(layout)
        self.game.current_player = BLACK
        success, msg = self.game.make_move(1, 0)  

        self.assertTrue(success, "A jogada de captura deveria ser válida")
        self.assertEqual(self.board.get_position(0, 0), EMPTY, "A pedra (0,0) deveria ter sido capturada")
        self.assertEqual(self.game.captured_by[BLACK], 1, "Preto deveria ter 1 pedra capturada")
        self.assertEqual(self.game.current_player, WHITE, "A vez deveria passar para Branco")

    def test_capture_group_of_stones(self):
        """Testa a captura de um grupo de pedras oponentes."""
        layout = """
        O O .
        X X .
        """
        self._setup_board(layout)
        self.game.current_player = BLACK
        success, msg = self.game.make_move(2, 0)  

        self.assertTrue(success)
        self.assertEqual(self.board.get_position(0, 0), EMPTY, "Pedra (0,0) deveria ser capturada")
        self.assertEqual(self.board.get_position(1, 0), EMPTY, "Pedra (1,0) deveria ser capturada")
        self.assertEqual(self.game.captured_by[BLACK], 2, "Preto deveria ter 2 pedras capturadas")
        self.assertEqual(self.game.current_player, WHITE, "A vez deveria passar para Branco")

    # --- TESTES DE PASSAR A VEZ ---

    def test_pass_turn_switches_player(self):
        """Testa se passar a vez corretamente troca o jogador."""
        self.assertEqual(self.game.current_player, BLACK, "Preto deveria começar")
        success, msg = self.game.pass_turn() 
        self.assertTrue(success)
        self.assertTrue(self.game.last_move_passed)
        self.assertEqual(self.game.current_player, WHITE)
        self.assertFalse(self.game.game_over)

    def test_two_consecutive_passes_end_game(self):
        """Testa se dois passes consecutivos encerram o jogo."""
        self.game.current_player = BLACK
        self.game.pass_turn()  
        self.assertEqual(self.game.current_player, WHITE)
        self.game.pass_turn()  
        self.assertTrue(self.game.game_over)
        self.assertIsNotNone(self.game.final_score)
        self.assertNotEqual(self.game.winner_message, "")

    def test_pass_after_move_does_not_end_game(self):
        """Testa se um passe após uma jogada normal não encerra o jogo."""
        self.game.current_player = BLACK
        self.game.make_move(0, 0)  
        success, msg = self.game.pass_turn()  
        self.assertTrue(success)
        self.assertFalse(self.game.game_over)
        self.assertTrue(self.game.last_move_passed)
        self.assertEqual(self.game.current_player, BLACK)

    # --- TESTES DE SUICÍDIO ---

    def test_suicide_move_is_prevented(self):
        """Testa se uma jogada de suicídio simples é proibida."""
        layout = """
        . X
        X .
        """
        self._setup_board(layout)
        self.game.current_player = WHITE 
        success, msg = self.game.make_move(0, 0)  
        self.assertFalse(success, "A jogada de suicídio deveria ser inválida")
        self.assertIn("suicídio", msg.lower())
        self.assertEqual(self.board.get_position(0, 0), EMPTY)
        self.assertEqual(self.game.current_player, WHITE)

    def test_suicide_allowed_if_it_captures(self):
        """Testa se uma jogada 'suicida' é permitida se ela capturar."""
        layout = """
        . X O
        X O .
        O . .
        """
        self._setup_board(layout)
        self.game.current_player = WHITE  
        success, msg = self.game.make_move(0, 0)  
        self.assertTrue(success, "A jogada deveria ser válida pois captura um grupo")
        self.assertEqual(self.board.get_position(0, 0), WHITE)
        self.assertEqual(self.board.get_position(1, 0), EMPTY)
        self.assertEqual(self.board.get_position(0, 1), EMPTY)
        self.assertEqual(self.game.captured_by[WHITE], 2)
        self.assertEqual(self.game.current_player, BLACK)


if __name__ == "__main__":
    unittest.main()
