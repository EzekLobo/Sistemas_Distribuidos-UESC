# run_game.py
# (Substitua todo o conteúdo deste arquivo)

import tkinter as tk
from tkinter import messagebox
import threading
import sys
import time
import os

# Importa a lógica do jogo e da rede
from go_game.game import Game
from go_game import network
from go_game.board import BLACK, WHITE

# --- Constantes da Interface ---
HOST = '127.0.0.1'
PORT = 8000
PLAYER_NAMES = {BLACK: "Preto (X)", WHITE: "Branco (O)"}

TAMANHO_CELULA = 40
MARGEM = 30
TAMANHO_GRID = 9
TAMANHO_CANVAS = (TAMANHO_CELULA * (TAMANHO_GRID - 1)) + (MARGEM * 2)

# --- Classe Principal da Aplicação ---

class GoGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Jogo de Go Distribuído (RPC)")
        self.master.resizable(False, False)
        
        # --- Variáveis de Estado do Jogo ---
        self.game_proxy = None
        self.my_role = None
        self.game_over = False
        self.current_player_turn = None # De quem é a vez

        # --- Frames da Interface ---
        self.master.configure(bg="#222")

        # 1. Frame de Conexão (Mostrado primeiro)
        self.conn_frame = tk.Frame(master, bg="#222")
        self.conn_frame.pack(padx=20, pady=40)
        self.conn_label = tk.Label(self.conn_frame, text=f"Tentando conectar ao servidor em {HOST}:{PORT}...", font=("Helvetica", 12), fg="white", bg="#222")
        self.conn_label.pack(pady=10)

        # 2. Frame do Jogo (Escondido)
        self.game_frame = tk.Frame(master, bg="#222")
        
        # Widgets de informação
        self.info_frame = tk.Frame(self.game_frame, bg="#222")
        self.info_frame.pack(fill="x", padx=10, pady=5)

        self.player_label = tk.Label(self.info_frame, text="Você é: ...", font=("Helvetica", 12), fg="white", bg="#222")
        self.player_label.pack(side="left")

        self.score_label = tk.Label(self.info_frame, text="Capturadas: P: 0 | B: 0", font=("Helvetica", 12), fg="white", bg="#222")
        self.score_label.pack(side="right")

        # Canvas do Tabuleiro
        self.canvas = tk.Canvas(self.game_frame, width=TAMANHO_CANVAS, height=TAMANHO_CANVAS, bg="#C19A6B") # Cor de madeira
        self.canvas.pack(padx=10)
        self.canvas.bind("<Button-1>", self.on_click_canvas)

        # Widgets de Status e Controle
        self.status_label = tk.Label(self.game_frame, text="Aguardando conexão...", font=("Helvetica", 14, "bold"), fg="lime", bg="#222")
        self.status_label.pack(pady=10)

        self.passar_btn = tk.Button(self.game_frame, text="Passar a Vez", font=("Helvetica", 12), bg="#444", fg="white", state="disabled", command=self.on_click_passar)
        self.passar_btn.pack(pady=10)

        self.desenhar_grid()
        
        # --- Inicia a lógica de conexão em outra thread ---
        threading.Thread(target=self.iniciar_conexao, daemon=True).start()

    def update_status(self, text, cor="white"):
        """Função segura para atualizar labels de outra thread."""
        self.status_label.config(text=text, fg=cor)

    def iniciar_conexao(self):
        """Lógica de 'try connect else host' (roda em uma Thread)."""
        proxy = network.get_client_proxy(HOST, PORT)

        if proxy is None:
            # --- LÓGICA DO HOST (JOGADOR 1 - PRETO) ---
            self.master.after(0, self.conn_label.config, {"text": "Nenhum servidor. Iniciando como Host (Preto)..."})
            self.my_role = BLACK
            
            local_game = Game()
            self.game_proxy = local_game
            
            if not network.start_server(local_game, '0.0.0.0', PORT):
                self.master.after(0, self.conn_label.config, {"text": "ERRO: Falha ao iniciar servidor."})
                return
            
            self.master.after(0, self.conn_label.config, {"text": "Aguardando Jogador 2 se conectar..."})
            local_game.wait_for_player_2()
            self.master.after(0, self.conn_label.config, {"text": "Jogador 2 conectado!"})

        else:
            # --- LÓGICA DO CLIENTE (JOGADOR 2 - BRANCO) ---
            self.master.after(0, self.conn_label.config, {"text": "Conectado ao Host! Você é o (Branco)."})
            self.my_role = WHITE
            self.game_proxy = proxy
            
            try:
                self.game_proxy.register_player_2()
            except Exception as e:
                self.master.after(0, self.conn_label.config, {"text": f"Erro ao registrar: {e}"})
                return

        # --- Ambos os jogadores chegam aqui ---
        self.master.after(0, self.mostrar_tela_jogo)

    def mostrar_tela_jogo(self):
        """Troca do frame de 'loading' para o frame do jogo."""
        self.conn_frame.pack_forget()
        self.game_frame.pack(padx=10, pady=10)
        
        self.player_label.config(text=f"Você é: {PLAYER_NAMES[self.my_role]}")
        
        # Inicia o loop de atualização
        self.iniciar_loop_de_atualizacao()

    def desenhar_grid(self):
        """Desenha as linhas do tabuleiro no canvas."""
        for i in range(TAMANHO_GRID):
            pos = MARGEM + i * TAMANHO_CELULA
            # Linhas verticais
            self.canvas.create_line(pos, MARGEM, pos, TAMANHO_CANVAS - MARGEM, fill="black")
            # Linhas horizontais
            self.canvas.create_line(MARGEM, pos, TAMANHO_CANVAS - MARGEM, pos, fill="black")
            
            # Labels (números das linhas/colunas)
            self.canvas.create_text(pos, MARGEM/2, text=str(i), fill="black") # Colunas
            self.canvas.create_text(MARGEM/2, pos, text=str(i), fill="black") # Linhas

    def desenhar_tabuleiro_e_pedras(self, board_state_str):
        """Limpa e redesenha o tabuleiro com as pedras."""
        self.canvas.delete("pedra") 
        
        linhas = board_state_str.strip().split("\n")
        board_linhas = [linha.split(" ", 1)[1] for linha in linhas[1:]]
        
        for y, linha in enumerate(board_linhas): # y é a linha
            pedras = linha.strip().split(" ")
            for x, pedra_char in enumerate(pedras): # x é a coluna
                if pedra_char == 'X':
                    cor = "black"
                elif pedra_char == 'O':
                    cor = "white"
                else:
                    continue 
                
                cx = MARGEM + x * TAMANHO_CELULA
                cy = MARGEM + y * TAMANHO_CELULA
                raio = (TAMANHO_CELULA // 2) - 2
                
                self.canvas.create_oval(cx - raio, cy - raio, cx + raio, cy + raio, fill=cor, outline="black", tags="pedra")

    def iniciar_loop_de_atualizacao(self):
        """Inicia o 'poller' que busca o estado do jogo."""
        if self.game_over:
            return
            
        threading.Thread(target=self.thread_get_game_state, daemon=True).start()

    def thread_get_game_state(self):
        """(THREAD) Busca o estado do jogo no servidor."""
        try:
            state = {
                "player_turn": self.game_proxy.get_current_player(),
                "board_str": self.game_proxy.get_board_state(),
                "captured": self.game_proxy.get_captured_count(),
                "game_over": self.game_proxy.get_game_over_status()
            }
            self.master.after(0, self.callback_atualizar_gui, state)
        except Exception as e:
            self.master.after(0, self.callback_erro_de_conexao, e)

    def callback_atualizar_gui(self, state):
        """(GUI THREAD) Atualiza a interface com o novo estado."""
        if self.game_over: 
            return

        self.game_over = state["game_over"]
        self.current_player_turn = state["player_turn"]
        
        capt_b = state["captured"][str(BLACK)]
        capt_w = state["captured"][str(WHITE)]
        self.score_label.config(text=f"Capturadas: P: {capt_b} | B: {capt_w}")

        self.desenhar_tabuleiro_e_pedras(state["board_str"])

        if self.game_over:
            self.update_status("FIM DE JOGO! Calculando pontuação...", "yellow")
            self.passar_btn.config(state="disabled")
            # Inicia a busca pela pontuação final
            threading.Thread(target=self.thread_get_final_score, daemon=True).start()
            return # Para o loop de atualização

        if self.current_player_turn == self.my_role:
            self.update_status("SUA VEZ. Faça sua jogada.", "lime")
            self.passar_btn.config(state="normal")
        else:
            self.update_status(f"Aguardando oponente ({PLAYER_NAMES[self.current_player_turn]})", "cyan")
            self.passar_btn.config(state="disabled")
            self.master.after(1500, self.iniciar_loop_de_atualizacao)

    def callback_erro_de_conexao(self, e):
        """(GUI THREAD) Chamado se a rede falhar."""
        if not self.game_over: 
            self.game_over = True
            messagebox.showerror("Erro de Rede", f"Conexão com o oponente perdida.\n\nDetalhe: {e}")
            self.master.destroy()

    def on_click_canvas(self, event):
        """(GUI THREAD) Chamado quando o usuário clica no tabuleiro."""
        if self.game_over or self.current_player_turn != self.my_role:
            return 

        coluna = round((event.x - MARGEM) / TAMANHO_CELULA)
        linha = round((event.y - MARGEM) / TAMANHO_CELULA)

        if not (0 <= coluna < TAMANHO_GRID and 0 <= linha < TAMANHO_GRID):
            return 

        self.update_status("Enviando jogada...", "yellow")
        self.passar_btn.config(state="disabled")
        
        threading.Thread(target=self.thread_fazer_jogada, args=(coluna, linha), daemon=True).start()

    def on_click_passar(self):
        """(GUI THREAD) Chamado quando o usuário clica em 'Passar'."""
        if self.game_over or self.current_player_turn != self.my_role:
            return

        self.update_status("Passando a vez...", "yellow")
        self.passar_btn.config(state="disabled")

        threading.Thread(target=self.thread_passar_vez, daemon=True).start()

    def thread_fazer_jogada(self, coluna, linha):
        """(THREAD) Envia a jogada (MOVE) para o servidor."""
        try:
            success, msg = self.game_proxy.make_move(coluna, linha)
            self.master.after(0, self.callback_apos_jogada, success, msg)
        except Exception as e:
            self.master.after(0, self.callback_erro_de_conexao, e)

    def thread_passar_vez(self):
        """(THREAD) Envia a jogada (PASS) para o servidor."""
        try:
            success, msg = self.game_proxy.pass_turn()
            self.master.after(0, self.callback_apos_jogada, success, msg)
        except Exception as e:
            self.master.after(0, self.callback_erro_de_conexao, e)

    def callback_apos_jogada(self, success, msg):
        """(GUI THREAD) Chamado após 'make_move' ou 'pass_turn'."""
        if not success:
            self.update_status(f"Jogada Inválida: {msg}", "red")
            self.passar_btn.config(state="normal")
        else:
            self.iniciar_loop_de_atualizacao()

    
    def thread_get_final_score(self):
        """(THREAD) Busca a pontuação final no servidor."""
        try:
            score = self.game_proxy.get_final_score()
            winner_msg = self.game_proxy.get_winner_message()
            
            self.master.after(0, self.callback_show_final_score, score, winner_msg)
        except Exception as e:
            self.master.after(0, self.callback_erro_de_conexao, e)

    def callback_show_final_score(self, score, winner_msg):
        """(GUI THREAD) Mostra a pontuação final e o vencedor."""
        
        score_b = score[str(BLACK)]
        score_w = score[str(WHITE)]

        self.update_status(winner_msg, "lime")
        self.score_label.config(text=f"Final: P: {score_b} | B: {score_w}")
        
        resultado_str = (
            f"Jogo Terminado!\n\n"
            f"{winner_msg}\n\n"
            f"--- Pontuação Final ---\n"
            f"Preto (X): {score_b}\n"
            f"Branco (O): {score_w} (inclui Komi de 6.5)\n"
        )
        messagebox.showinfo("Fim de Jogo", resultado_str)


# --- Ponto de Entrada da Aplicação ---
if __name__ == "__main__":
    """
    Este é o ponto de entrada principal.
    Ele cria a janela raiz do Tkinter
    e instancia a nossa classe principal GoGUI.
    """
    root = tk.Tk()
    app = GoGUI(root)
    root.mainloop()