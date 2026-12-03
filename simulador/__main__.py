import json
import socket
import time

# --- constantes (vão para o config.json na req. 7.3) ---
HOST = '127.0.0.1'
PORTA = 5002
PERIODO = 0.05
PULA_MU = 'MU-02'
PULA_MENOR = 5
PULA_MAIOR = 8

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
        "rmsC" : corrente
    }
    return dados


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sequencias = {"MU-01" : 1, "MU-02" : 1,  "MU-03" : 1} # cada MU tem a sua: que estrutura guarda "MU -> número"?

    proximo_disparo = time.monotonic()
    inicio = time.monotonic()
    conta_ciclos = 0
    
    while True:
        tempo_decorrido = time.monotonic() - inicio
        
        for id_mu, corrente in MUS.items():

            if id_mu == PULA_MU and PULA_MENOR <= tempo_decorrido <= PULA_MAIOR:
                continue

            pacote = montar_pacote(id_mu, sequencias[id_mu], corrente)      # 1. montar o pacote
            pacote_bytes = json.dumps(pacote).encode("utf-8")               # 2. dicionário -> bytes 
            sock.sendto(pacote_bytes, (HOST, PORTA))                        # 3. enviar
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
            
        # 7. a cada ~1 s: imprimir total enviado e tempo decorrido.
        if conta_ciclos % round(1/PERIODO) == 0:
            total_pacotes = conta_ciclos * len(MUS)
            tempo = time.monotonic() - inicio
            taxa = total_pacotes/tempo
            print("Total de Pacotes =", total_pacotes)
            print(f"Tempo Decorrido = {tempo:.2f} s")
            print(f"Taxa= {taxa:.2f} pct/s")



if __name__ == "__main__":
    main()