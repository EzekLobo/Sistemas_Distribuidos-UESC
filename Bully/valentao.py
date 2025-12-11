from mpi4py import MPI
import time, sys

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
name = f"P{rank + 1}"

WANTED_P  = 5
STARTER_P = 1

if STARTER_P > size:
    STARTER_P = 1

TARGET = (WANTED_P - 1) if size >= WANTED_P else (size - 1)
STARTER = STARTER_P - 1

TIMEOUT = 3.0 + (rank * 0.2)
state, timer, oks = 0, 0, []

if rank == TARGET:
    while True: time.sleep(1000)

if rank == STARTER:
    time.sleep(1)
    if rank == TARGET:
        print(f"[ERRO] P{STARTER_P} deveria iniciar, mas ele está morto!")
    else:
        t_name = f"P{TARGET + 1}"
        print(f"{'#'*60}\n SIMULAÇÃO: {size} Procs. Alvo da Falha: {t_name}\n"
              f" [AÇÃO] {name} percebe a falha e inicia a eleição.\n{'#'*60}\n"
              f"{'PROC':^6} | {'AÇÃO':^10} -> {'DESTINOS':^10} | {'RESPOSTAS'}\n{'-'*60}")
        
        for d in range(rank + 1, size): comm.send({'t': 1, 's': rank}, dest=d)
        state, timer, oks = 1, time.time(), []

def log(acao, dest, resp):
    resp.sort(key=lambda x: int(x[1:]))
    r_str = ", ".join(resp) + " enviam OK." if resp else "Nenhuma resposta."
    print(f"[{name:^4}] | {acao:<10} -> {dest:<10} | {r_str}", flush=True)

while True:
    if comm.Iprobe():
        data = comm.recv()
        msg_t, sender = data['t'], data['s']
        s_name = f"P{sender + 1}"

        if msg_t == 1:
            comm.send({'t': 2, 's': rank}, dest=sender)
            if state != 1: 
                for d in range(rank + 1, size): comm.send({'t': 1, 's': rank}, dest=d)
                state, timer, oks = 1, time.time(), []

        elif msg_t == 2 and state == 1:
            oks.append(s_name)

        elif msg_t == 3:
            break

    if state == 1 and (time.time() - timer > TIMEOUT):
        nxt = rank + 2
        d_str = "Ninguém" if nxt > size else (f"P{size}" if nxt == size else f"P{nxt}-P{size}")
        
        if oks:
            log("Eleição", d_str, oks)
            state = 2
        else:
            log("Eleição", d_str, [])
            print(f"[{name:^4}] | {'DECLARA':<10}    {'TODOS':<10} | EU SOU O COORDENADOR!", flush=True)
            for i in range(size):
                if i != rank: comm.send({'t': 3, 's': rank}, dest=i)
            break
    
    time.sleep(0.05)