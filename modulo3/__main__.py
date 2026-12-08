import queue
import socket
import threading
import sys
import json
from pathlib import Path
from PySide6.QtWidgets import QApplication
from modulo3.recepcao import laco_rx
from modulo3 import tela
from modulo3.comando import laco_cmd

CAMINHO_CONFIG = Path(__file__).parent.parent / "config.json"

TAM_FILA = 10000
TAM_FILA_CONF = 100 # ~100 s de pulsação de uma chave
# Buffer do socket no kernel: aguenta rajadas (o 5a manda ~1000 alarmes em 100 ms) enquanto a T_RX não lê.
# O Linux limita ao net.core.rmem_max (4 MB neste PC) e dobra o valor: pedindo 4 MB, ficam 8 MB.
# Perdas por buffer cheio: coluna RcvbufErrors em /proc/net/snmp (linha Udp:).
TAM_BUFFER_RX = 4 * 1024 * 1024

def ler_config():
    try:
        with open(CAMINHO_CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"arquivo inexistente: {CAMINHO_CONFIG}")
    except json.JSONDecodeError as e:
        sys.exit(f"config.json com erro na linha {e.lineno}, coluna {e.colno}: {e.msg}")

def main():
    cfg = ler_config()
    
    fila = queue.Queue(maxsize=TAM_FILA)
    contadores = {"invalidos": 0, "fila_cheia": 0, "ultimo_recusado" : None}

    fila_conf = queue.Queue(maxsize=TAM_FILA_CONF)
    fila_pedidos = queue.Queue()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, TAM_BUFFER_RX)
    sock.bind((cfg["rede"]["host"], cfg["rede"]["porta_rx"]))      # se a porta estiver ocupada, o erro aparece AQUI (E1 → E2)

    t_rx = threading.Thread(target=laco_rx, args=(sock, fila, contadores, fila_conf), daemon=True)
    t_rx.start()

    sock_cmd = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # socket só de envio da T_CMD
    t_cmd = threading.Thread(target=laco_cmd,
                             args=(fila_pedidos, fila_conf, fila, sock_cmd, (cfg["rede"]["ip_m6"],cfg["rede"]["porta_cmd"] )),
                             daemon=True)
    t_cmd.start()

    app = QApplication(sys.argv)
    janela = tela.JanelaPrincipal(fila, contadores, fila_pedidos, cfg["circuito"], cfg["mapa"])
    janela.show()
    sys.exit(app.exec())



if __name__ == "__main__":
    main()