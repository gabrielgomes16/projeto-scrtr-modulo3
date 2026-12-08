import json
import time
import queue
import socket

CAMPOS_OBRIGATORIOS = {
        "MED_PERIODICA"     : ["idMU", "sequencia", "estado", "rmsA", "rmsB", "rmsC"],                                 # módulo 1
        "MED_EVENTO"        : ["idMU", "sequencia", "rmsRapido", "fasesDisparadas"],                                   # módulo 1
        "protection_event"  : ["mcu_id", "ts", "function","event", "trip", "result50","result51", "current", "seq"],   # Módulo 2
        "ALARME"            : ["idAlarme", "nivel", "codigoEvento", "estado", "x", "y"],                               # Módulo 5
        "EST_CHAVE"         : ["idChave", "estado", "idRequisicao", "timestampMs"],                                    # Módulo 6
        "RELATORIO_M4"      : ["sequencia", "timestampMs", "qtdCondicoes", "condicoesAtendidas"]                       # Módulo 4
    }

def validar(dados):

    # 1. bytes -> texto
    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError:
        return None

    # 2. texto -> JSON
    try:
        pacote = json.loads(texto)
    except json.JSONDecodeError:
        return None

    # 3. é um dicionário?
    if not isinstance(pacote, dict):
        return None

    # 4. tem "tipo"?
    if 'tipo' not in pacote:
        return None

    # 5. tipo é uma string?
    if not isinstance(pacote['tipo'], str):
        return None 

    # 6. o tipo é conhecido?
    if pacote['tipo'] not in CAMPOS_OBRIGATORIOS:
        return None
    
    # 7. os campos obrigatórios DESTE tipo estão todos presentes?
    for campo in CAMPOS_OBRIGATORIOS[pacote['tipo']]:
        if campo not in pacote:
            return None

    return pacote

def laco_rx(sock, fila, contadores, fila_conf):
    while True:
        dados, origem = sock.recvfrom(65535) 
        instante = time.perf_counter()
        pacote = validar(dados)

        if pacote is None:
            contadores['invalidos'] += 1
            contadores['ultimo_recusado'] = (origem, dados[:120])
            continue

        try:
            fila.put_nowait((instante, pacote))
        except queue.Full:
            contadores['fila_cheia'] += 1

        if pacote['tipo'] == 'EST_CHAVE':
            try:
                fila_conf.put_nowait(pacote)
            except queue.Full:
                pass