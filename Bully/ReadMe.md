# 🗳️ Algoritmo Bully com mpi4py  
Simulação de eleição distribuída com detecção de falha

## 📌 Descrição
Este projeto implementa uma simulação do **Algoritmo Bully** utilizando **MPI (Message Passing Interface)** com a biblioteca **mpi4py** em Python.

A execução envolve múltiplos processos, onde um processo inicializa uma eleição após detectar a falha do coordenador. O algoritmo segue a lógica clássica:

- Processos de menor ID enviam mensagens de **eleição** para processos de ID maior.
- Processos que recebem solicitações respondem com **OK** e iniciam uma nova eleição se ainda não estiverem elegendo.
- O processo que não recebe respostas de IDs maiores se torna o **coordenador** e notifica todos os demais.

O código também **simula a queda de um processo específico**, mantendo-o bloqueado para não responder.

---

## 🏗️ Funcionalidades

- Simulação da falha de um processo (coordenador desejado)
- Início automático de eleição por um processo inicial configurável
- Envio e recebimento de mensagens MPI (`t=1` eleição, `t=2` OK, `t=3` fim)
- Timeout individual por processo
- Log formatado mostrando ações, destinos e respostas
- Determinação automática do novo coordenador

---

## ⚙️ Como funciona a simulação

###  Processo que será "derrubado"

WANTED_P = 3

### Processo que inicia a eleição
STARTER_P = 1

### Simulação de falha
if rank == TARGET:
    while True:
        time.sleep(1000)


Esse processo fica "congelado", simulando a falha.

## ▶️ Como executar

1. Instale o MPI e o mpi4py

### Linux (MPICH):

sudo apt install mpich
pip install mpi4py


### Windows (Microsoft MPI):

Instale Microsoft MPI (MS-MPI)

### Instale mpi4py:

pip install mpi4py

2. Execute o programa

Exemplo com 5 processos:

mpiexec -n 5 python bully.py
