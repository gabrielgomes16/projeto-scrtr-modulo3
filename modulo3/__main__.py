import queue
import socket
import threading
import sys
from PySide6.QtWidgets import QApplication
from modulo3.recepcao import laco_rx
from modulo3 import tela

HOST ='0.0.0.0'          
PORTA = 8080
TAM_FILA = 10000      


def main():
    fila = queue.Queue(maxsize=TAM_FILA)
    contadores = {"invalidos": 0, "fila_cheia": 0, "ultimo_recusado" : None}

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORTA))      # se a porta estiver ocupada, o erro aparece AQUI (E1 → E2)

    t_rx = threading.Thread(target=laco_rx, args=(sock, fila, contadores), daemon=True)
    t_rx.start()

    app = QApplication(sys.argv)
    janela = tela.JanelaPrincipal(fila, contadores)
    janela.show()
    sys.exit(app.exec())



if __name__ == "__main__":
    main()