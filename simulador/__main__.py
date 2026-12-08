import json
import socket
import threading
import time

HOST_M3 = '127.0.0.1'
PORTA_M3 = 8080

HOST_M4 = '10.10.127.255'
PORTA_M4 = 5004

HOST_M2 = '255.255.255.255'
PORTA_M2 = 5000

DESTINOS = [(HOST_M3, PORTA_M3) , (HOST_M2, PORTA_M2), (HOST_M4, PORTA_M4)]

PERIODO = 0.05
PULA_MU = 'MU-02'
PULA_MENOR = 5
PULA_MAIOR = 8
CURTO_MU = 'MU-01'
CURTO_INICIO = 10
CURTO_FIM = 15
CURTO = 300

QUANTIDADE_UN = 200

ENDERECOS = {1: ('Condomínio Rossi Piazzi', -18.9180, -48.2528),2: ('UFU Santa Mônica', -18.9177, -48.2601), 
             3: ('Rodoviária Uberlândia', -18.9051, -48.2851),4: ('Mercado Municipal', -18.9181, -48.2819), 
             5: ('Center Shopping', -18.9089, -48.2613)}

CODIGO_EVENTO = {'QUEDA_ENERGIA' : 1, 'SUBTENSAO': 2}

# MUs simuladas: idMU -> corrente (A), valores do teste T-01
MUS = {"MU-01" : 1.0, "MU-02" : 2.0,  "MU-03" : 3.0}

def montar_pacote(id_mu, sequencia, corrente):
    dados = {
        "tipo" : "MED_PERIODICA",
        "idMU" : id_mu,
        "sequencia" : sequencia,
        "estado" : "NORMAL",
        "rmsA" : corrente,
        "rmsB" : corrente,
        "rmsC" : corrente,
        "id" : int(id_mu.split("-")[1]),
        "ts" : int(time.time() * 1000)
    }
    dados['current'] = max(dados['rmsA'], dados['rmsB'], dados['rmsC'])

    return dados


def montar_evento(id_mu, sequencia, corrente):
    fases = {"A": corrente, "B": corrente, "C": corrente}
    return {
        "versao": 1,
        "tipo": "MED_EVENTO",
        "idMU": id_mu,
        "sequencia": sequencia,              # contador comum aos dois tipos MED_ 
        "estado": "EVENTO",
        "fasesDisparadas": ["A", "B", "C"],  # acumulativo desde o início do evento
        "fasesAtivas": ["A", "B", "C"],      # acima do limiar neste quadro
        "rmsRapido": fases,                  # RMS de 32 amostras: é o que o M4 lê como Ia/Ib/Ic
        "janelaRms": 64,
        "rmsJanela": fases,
        "id": int(id_mu.split("-")[1]),
        "ts": int(time.time() * 1000),
        "current": corrente,
    }

def montar_alarme(id_alarme, lat, long, qtd, estado, codigo_evento):
    return {
        "tipo" : "ALARME_CEP",
        "idAlarme" : id_alarme,
        "codigoEvento" : CODIGO_EVENTO[codigo_evento],
        "latitude" : lat,
        "longitude" : long,
        "qtdUnidades" : qtd,
        "estado" : estado
    }

def laco_teclado(curto_manual, evento_manual):
    """T_TECLADO: espera comandos no terminal. Fica numa thread própria porque
    input() bloqueia; no laço de envio ele pararia os pacotes."""
    while True:
        try:
            linha = input().strip().lower()
        except EOFError:        # Ctrl+D ou entrada fechada: sem teclado, o envio continua
            return
        if linha == "curto":
            if curto_manual.is_set():
                curto_manual.clear()
                print(">>> curto DESLIGADO")
            else:
                curto_manual.set()
                print(f">>> curto LIGADO: {CURTO_MU} a {CURTO} A")
        elif linha == "evento":
            if evento_manual.is_set():
                evento_manual.clear()
                print(">>> evento DESLIGADO: volta a MED_PERIODICA")
            else:
                evento_manual.set()
                print(f">>> evento LIGADO: {CURTO_MU} manda MED_EVENTO no lugar da periódica")
        elif linha:
            print(">>> comando desconhecido; use: curto, evento")


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sequencias = {"MU-01" : 1, "MU-02" : 1,  "MU-03" : 1} # cada MU tem a sua

    proximo_disparo = time.monotonic()
    inicio = time.monotonic()
    conta_ciclos = 0

    curto_manual = threading.Event()        # flags compartilhadas entre T_TECLADO e o laço de envio
    evento_manual = threading.Event()
    threading.Thread(target=laco_teclado, args=(curto_manual, evento_manual), daemon=True).start()
    print("comandos (+ Enter): 'curto' liga/desliga 300 A; 'evento' liga/desliga MED_EVENTO")

    while True:
        tempo_decorrido = time.monotonic() - inicio
        
        for id_mu, corrente in MUS.items():

            if id_mu == PULA_MU and PULA_MENOR <= tempo_decorrido <= PULA_MAIOR:
                continue

            curto_por_tempo = CURTO_INICIO <= tempo_decorrido <= CURTO_FIM
            if id_mu == CURTO_MU and (curto_por_tempo or curto_manual.is_set()):
                corrente = CURTO
            
            if id_mu == CURTO_MU and evento_manual.is_set():
                pacote = montar_evento(id_mu, sequencias[id_mu], corrente)  # 1. montar o pacote (evento)
            else:
                pacote = montar_pacote(id_mu, sequencias[id_mu], corrente)  # 1. montar o pacote (periódica)
            pacote_bytes = json.dumps(pacote).encode("utf-8")               # 2. dicionário -> bytes 
            for destino in DESTINOS:
                sock.sendto(pacote_bytes, destino)                          # 3. enviar
            sequencias[id_mu] += 1                                          # 4. avançar a sequência DESTA MU
            
        conta_ciclos += 1
        
        proximo_disparo += PERIODO # Avança o alvo ideal na linha do tempo

        tempo_restante = proximo_disparo - time.monotonic()  # Calcula exatamente quanto falta até o próximo alvo

        if tempo_restante > 0:
            time.sleep(tempo_restante)
        else:
            # A tarefa demorou mais que o próprio PERIODO!
            # Evita o "efeito metralhadora" (catch-up) se o atraso for grande
            proximo_disparo = time.monotonic()
            
        #  a cada ~1 s: imprimir total enviado e tempo decorrido.
        if conta_ciclos % round(1/PERIODO) == 0:
            total_pacotes = conta_ciclos * len(MUS)
            tempo = time.monotonic() - inicio
            taxa = total_pacotes/tempo
            print("Total de Pacotes =", total_pacotes)
            print(f"Tempo Decorrido = {tempo:.2f} s")
            print(f"Taxa= {taxa:.2f} pct/s")



if __name__ == "__main__":
    main()