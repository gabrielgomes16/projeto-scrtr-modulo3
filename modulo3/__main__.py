import queue
import socket
import threading
import time
from modulo3.recepcao import laco_rx

HOST ='0.0.0.0'          
PORTA = 5002
TAM_FILA = 10000      


def main():
    fila = queue.Queue(maxsize=TAM_FILA)
    contadores = {"invalidos": 0, "fila_cheia": 0}

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORTA))      # se a porta estiver ocupada, o erro aparece AQUI (E1 → E2)

    t_rx = threading.Thread(target=laco_rx, args=(sock, fila, contadores), daemon=True)
    t_rx.start()

    # --- consumidor de TESTE: sai na etapa 3, quando a T_GUI entrar ---
    while True:
        time.sleep(1)
        por_mu = {}
        while True:
            try:
                item = fila.get_nowait() 
            except queue.Empty: 
                break
            instante, pacote = item
            por_mu[pacote["idMU"]] = por_mu.get(pacote["idMU"], 0) + 1
        # esvaziar a fila: repetir get_nowait() até dar queue.Empty (aí, break)
        # cada item é (instante, pacote): contar +1 em por_mu[pacote["idMU"]]
        print(f"{por_mu} │ inválidos: {contadores['invalidos']} │ fila cheia: {contadores['fila_cheia']} │ na fila: {fila.qsize()}") 


if __name__ == "__main__":
    main()