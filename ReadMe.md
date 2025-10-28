# 🎲 Jogo de Go Distribuído (9x9)

## 📝 Descrição

Implementação de uma versão distribuída do jogo de tabuleiro Go (com tabuleiro 9x9), desenvolvido como projeto para a disciplina de Sistemas Distribuídos do curso de Ciência da Computação. O jogo permite que dois jogadores se enfrentem em máquinas diferentes (ou na mesma máquina para testes), utilizando RPC (Remote Procedure Call) através da biblioteca `xmlrpc` do Python para a comunicação de rede.

O projeto inclui a lógica completa das regras essenciais do Go, contagem de pontos no final e uma interface gráfica simples construída com `tkinter`.

## ✨ Funcionalidades Implementadas

* **Tabuleiro 9x9:** Representação gráfica e lógica do tabuleiro.
* **Comunicação Distribuída:** Utilização de RPC (`xmlrpc.server` e `xmlrpc.client`) para comunicação entre os dois jogadores.
* **Lógica Inteligente de Conexão:** O primeiro jogador a executar torna-se automaticamente o Host (servidor), e o segundo conecta-se como Cliente.
* **Regras Essenciais do Go:**
    * Colocação de pedras (Preto joga primeiro).
    * Cálculo de Liberdades.
    * Captura de pedras ou grupos sem liberdades.
    * Prevenção de Suicídio (permitido apenas se a jogada capturar oponentes).
    * Regra do Ko (proibição de repetição imediata do estado do tabuleiro).
    * Fim de Jogo por dois passes consecutivos.
* **Pontuação Final:**
    * Cálculo de Território (usando algoritmo flood-fill).
    * Soma de Território + Pedras Capturadas.
    * Aplicação de Komi (6.5 pontos para o Branco).
    * Declaração do vencedor.
* **Interface Gráfica:** Interface simples com `tkinter` mostrando o tabuleiro, status, capturas e permitindo jogadas por clique.
* **Testes Automatizados:** Suíte de testes (`unittest`) para validar a lógica das regras (`test_specific_rules.py`).

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3
* **Comunicação:** `xmlrpc.server`, `xmlrpc.client` (bibliotecas padrão do Python)
* **Interface Gráfica:** `tkinter` (biblioteca padrão do Python)
* **Testes:** `unittest` (biblioteca padrão do Python)
* **Concorrência:** `threading` (para o servidor RPC, interface gráfica responsiva e segurança da lógica do jogo)

## 📁 Estrutura do Projeto