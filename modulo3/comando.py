"""T_CMD: comando das chaves.

Contrato (M6):
    pedido     (fila_pedidos, vem da tela) : (id_chave, acao), ex.: ("CH-01", "ABRIR")
    confirmação (fila_conf, vem da T_RX)   : dicionário do EST_CHAVE (103/1) já validado
    resultado  (fila_tela, vai para a tela): (instante, {"tipo": "RESULTADO_CMD", "idChave", "acao",
                                              "idRequisicao", "resultado"})
                                              resultado: "CONCLUIDO", "RECUSADO" ou "FALHA"
    destino = (IP do M6, 5006)
"""
import json
import queue
import time

ESPERA_CONF_S = 0.1     
MAX_ENVIOS = 3          

# Estado que a chave deve ter depois de cada ação 
ESTADO_ESPERADO = {"ABRIR": "ABERTA", "FECHAR": "FECHADA"}


def laco_cmd(fila_pedidos, fila_conf, fila_tela, sock, destino):
    id_requisicao = 0                      # 0 = "nenhum comando" 

    while True:
        # Espera o próximo pedido da tela. Esta thread não faz mais nada enquanto isso
            
        item = fila_pedidos.get()
        id_chave, acao = item

        # Esvazia a fila, nao deixa acumular as pulsacoes por chaves acumuladas
        while True:
            try:
                _ = fila_conf.get_nowait() 
            except queue.Empty: 
                break

        # idRequisicao novo e o pacote 103/2 
        id_requisicao += 1
        pacote = {"tipo" : "CMD_CHAVE", "idChave" : id_chave, "acao" : acao, "idRequisicao" : id_requisicao}
        dados = json.dumps(pacote).encode("utf-8")

        resultado = "FALHA"                                
        for envio in range(MAX_ENVIOS):
            sock.sendto(dados, destino)                                 
            prazo = time.monotonic() + ESPERA_CONF_S                     # prazo deste envio 

            # espera a confirmação até o prazo
            while True:
                restante = prazo - time.monotonic()

                if restante <= 0:
                    break                     # a janela deste envio acabou → próximo envio
                try:
                    est = fila_conf.get(timeout=restante)
                except queue.Empty:
                    break
                # Chegou um EST_CHAVE
                if est['idChave'] != pacote['idChave'] or est['idRequisicao'] != pacote["idRequisicao"]:
                    continue                  # pulsação ou resposta antiga: ignora e espera o restante
                if est['estado'] == ESTADO_ESPERADO[acao]:
                    resultado = "CONCLUIDO"
                else:
                    resultado = "RECUSADO"
                break

            if resultado != "FALHA":
                break                         # chegou resposta: não reenvia 

        # Avisa a tela pelo mesmo caminho da T_RX : (instante, pacote)
        fila_tela.put((time.perf_counter(), {"tipo" : "RESULTADO_CMD", "idChave" : id_chave, "acao" : acao, "idRequisicao" : id_requisicao, "resultado" : resultado}))
