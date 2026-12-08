import queue
import time
from collections import deque
from collections import Counter
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QMessageBox
from modulo3.unifilar import Unifilar
from modulo3.mapa import Mapa

PERIODO_TIQUE_MS = 100     # req. 5.1
MAX_PONTOS = 60000         # sua resposta 2
JANELA_S = 60              # req. 1.2 (10 a 600 s)
PERIODO_LIMITE = 1
PERIODO_LIMITE_CHAVE = 3
RAIO_NIVEL = {1: 70, 2: 210, 3: 850, 4: 3400}
NOME_EVENTO = {1: "QUEDA_ENERGIA", 2: "SUBTENSAO"}

class JanelaPrincipal(QMainWindow):
    def __init__(self, fila, contadores, fila_pedidos, circuitos, mapa):
        super().__init__()
        self.setWindowTitle("Módulo 3 — Monitoramento")
        self.resize(1000, 700)

        self.fila = fila
        self.contadores = contadores
        self.fila_pedidos = fila_pedidos
        self.circuitos = circuitos

        self.t0 = time.perf_counter()   # origem do eixo de tempo

        self.mus = {}                   # idMU -> tudo da MU 
        self.chaves = {}
        self.alarmes = {}
        self.absorvidos = {}            # idAlarme do filho -> idAlarme do pai 

        self.chaves_nao_mapeadas = set()
        self.contagem_tipos = Counter() 
        self.num_invalidos = 0

        # layout: barra de texto em cima, gráficos embaixo
        central = QWidget()
        caixa = QVBoxLayout(central)
        self.barra = QLabel("aguardando pacotes…")
        self.barra.setAlignment(Qt.AlignCenter)
        self.graficos = pg.GraphicsLayoutWidget()
        caixa.addWidget(self.barra)

        # unifilar
        self.unifilar = Unifilar(self.circuitos, self.clicou_chave)
        caixa.addWidget(self.unifilar)

        # linha do resultado do último comando
        painel = QHBoxLayout()
        self.lbl_cmd = QLabel("")
        painel.addWidget(self.lbl_cmd)
        caixa.addLayout(painel)

        # gráficos à esquerda, mapa à direita
        linha = QHBoxLayout()
        linha.addWidget(self.graficos, 3)                          
        self.mapa = Mapa(mapa["centro"], mapa["zoom"])     
        linha.addWidget(self.mapa, 2)                              
        caixa.addLayout(linha)
        self.setCentralWidget(central)

        # relógio da T_GUI: chama self.tique a cada 100 ms
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tique)
        self.timer.start(PERIODO_TIQUE_MS)

    def criar_mu(self, id_mu):
        """Cria o gráfico e as séries de uma MU nova"""
        grafico = self.graficos.addPlot(row=len(self.mus), col=0, title=id_mu)
        grafico.addLegend()
        grafico.showGrid(x=True, y=True)
        grafico.setLabel("bottom", "tempo", units="s")
        grafico.setLabel("left", "corrente RMS", units="A")
        grafico.setDownsampling(auto=True, mode="peak")   
        grafico.setClipToView(True)
        curvas = [grafico.plot(pen=cor, name=fase)
                  for cor, fase in (("r", "A"), ("g", "B"), ("b", "C"))]
        self.mus[id_mu] = {
            "grafico": grafico,
            "curvas": curvas,
            "estado" : "DESCONHECIDA",
            "instante_ultimo_pacote" : time.perf_counter(),
            "t": deque(maxlen=MAX_PONTOS),
            "a": deque(maxlen=MAX_PONTOS),
            "b": deque(maxlen=MAX_PONTOS),
            "c": deque(maxlen=MAX_PONTOS),
        }

    def pedir_comando(self, id_chave, acao):
        """Req. 3.2: confirmação em dois passos, cancelar não envia nada."""
        r = QMessageBox.question(self, "Confirmar comando", f"{acao} a chave {id_chave}?")
        if r == QMessageBox.StandardButton.Yes:
            self.fila_pedidos.put((id_chave, acao))
            self.lbl_cmd.setText(f"{acao} {id_chave}: aguardando confirmação…")

    def redesenhar(self):
        """Entrega as séries ao pyqtgraph. Uma vez por tique, depois de esvaziar a fila."""
        for mu in self.mus.values():
            t = np.fromiter(mu["t"], dtype=float, count=len(mu["t"]))
            for curva, fase in zip(mu["curvas"], ("a", "b", "c")):
                y = np.fromiter(mu[fase], dtype=float, count=len(mu[fase]))
                curva.setData(t, y)
            if len(t):
                mu["grafico"].setXRange(max(0.0, t[-1] - JANELA_S), t[-1], padding=0)

    def clicou_chave(self, id_chave):
        if id_chave not in self.chaves or self.chaves[id_chave]['estado'] == 'DESCONHECIDA':
            self.lbl_cmd.setText(f"{id_chave}: comando bloqueado - estado desconhecido, sem resposta do M6")
            return

        if self.chaves[id_chave]['estado'] == 'FECHADA':
            acao = 'ABRIR'
        else:
            acao = 'FECHAR'
        self.pedir_comando(id_chave, acao)             

    def tique(self):
        while True:
            try:
                item = self.fila.get_nowait() 
            except queue.Empty: 
                break
            instante, pacote = item

            if pacote['tipo'] in ('MED_PERIODICA', 'MED_EVENTO'):
                id_mu = pacote['idMU']
                if id_mu not in self.mus:
                    self.criar_mu(id_mu)

                self.mus[id_mu]["instante_ultimo_pacote"] = instante
                
                if pacote['tipo'] == 'MED_PERIODICA':
                    self.mus[id_mu]["t"].append(instante - self.t0)

                    if pacote['estado'] == 'ERRO':
                        self.mus[id_mu]["a"].append(float('nan'))
                        self.mus[id_mu]["b"].append(float('nan'))
                        self.mus[id_mu]["c"].append(float('nan'))
                    else:
                        self.mus[id_mu]["a"].append(pacote['rmsA'])
                        self.mus[id_mu]["b"].append(pacote['rmsB'])
                        self.mus[id_mu]["c"].append(pacote['rmsC'])
                else:
                    self.mus[id_mu]["t"].append(instante - self.t0)
                    self.mus[id_mu]["a"].append(pacote['rmsRapido']['A'])
                    self.mus[id_mu]["b"].append(pacote['rmsRapido']['B'])
                    self.mus[id_mu]["c"].append(pacote['rmsRapido']['C'])
                self.contagem_tipos[pacote['tipo']] += 1

                if self.mus[id_mu]["estado"] == 'DESCONHECIDA' or self.mus[id_mu]["estado"] == 'SEM COMUNICAÇÃO':
                    self.mus[id_mu]["estado"] = "NORMAL"
                    self.mus[id_mu]["grafico"].setTitle(id_mu)
                    for curva, cor in zip(self.mus[id_mu]["curvas"], ("r", "g", "b")):
                        curva.setPen(cor)

            elif pacote['tipo'] == 'EST_CHAVE':
                id_chave = pacote['idChave']

                if id_chave not in self.unifilar.chaves:
                    self.chaves_nao_mapeadas.add(id_chave)
                    self.contagem_tipos[pacote['tipo']] += 1
                    continue

                if id_chave not in self.chaves:
                    self.chaves[id_chave] = {"estado" : "DESCONHECIDA", "instante_ultimo_pacote" : instante}

                self.chaves[id_chave]["instante_ultimo_pacote"] = instante

                if pacote['estado'] != self.chaves[id_chave]['estado']:
                    self.chaves[id_chave]['estado'] = pacote['estado']
                    self.unifilar.atualizar_chave(id_chave, self.chaves[id_chave]['estado'])

                self.contagem_tipos[pacote['tipo']] += 1

            elif pacote['tipo'] == 'RESULTADO_CMD':
                if pacote['resultado'] == 'CONCLUIDO':
                    self.lbl_cmd.setText(f"{pacote['acao']} {pacote['idChave']} : comando concluído")
                elif pacote['resultado'] == 'RECUSADO':
                    self.lbl_cmd.setText(f"{pacote['acao']} {pacote['idChave']} - comando recusado: chave bloqueada por trip")
                else:
                    self.lbl_cmd.setText(f"{pacote['acao']} {pacote['idChave']} : falha no comando, sem resposta do M6 após 3 tentativas")

                self.contagem_tipos[pacote['tipo']] += 1

            elif pacote['tipo'] == 'ALARME':
                id_alarme = pacote['idAlarme']
                lat, lon = self.mapa.metros_para_latlon(pacote['x'], pacote['y'])
                raio = RAIO_NIVEL.get(pacote['nivel'], 200)
                codigo = pacote['codigoEvento']
                texto = f"{NOME_EVENTO.get(codigo, f'evento {codigo}')} {pacote.get('idNo', '')}"
                if 'nAfetadas' in pacote:
                    texto += f" - {pacote['nAfetadas']} UC"

                estado = pacote['estado']
                if estado in ('ATIVO', 'ATUALIZADO') and id_alarme in self.absorvidos:
                    pass        
                elif estado in ('ATIVO', 'ATUALIZADO') and id_alarme not in self.alarmes:
                    self.mapa.criar_alarme(id_alarme, lat, lon, raio, texto)
                    self.alarmes[id_alarme] = pacote
                elif estado in ('ATIVO', 'ATUALIZADO') and id_alarme in self.alarmes:
                    self.mapa.atualizar_alarme(id_alarme, lat, lon, raio, texto)
                    self.alarmes[id_alarme] = pacote
                elif estado == 'ENCERRADO':
                    if id_alarme in self.alarmes:
                        self.mapa.remover_alarme(id_alarme)
                        del self.alarmes[id_alarme]
                    # se era um pai: libera os filhos (a liberação, TA4, manda um ATIVO novo de cada um)
                    for filho in [f for f, pai in self.absorvidos.items() if pai == id_alarme]:
                        del self.absorvidos[filho]
                    # se era um filho que terminou enquanto absorvido (TA6): sai da lista
                    self.absorvidos.pop(id_alarme, None)

                if estado != 'ENCERRADO':
                    for filho in pacote.get('idsFilhos', []):
                        self.absorvidos[filho] = id_alarme
                        if filho in self.alarmes:
                            self.mapa.remover_alarme(filho)
                            del self.alarmes[filho]

                self.contagem_tipos[pacote['tipo']] += 1
            else:
                print(pacote)
                self.contagem_tipos[pacote['tipo']] += 1
            
        for id_mu in self.mus:
            calado = time.perf_counter() - self.mus[id_mu]["instante_ultimo_pacote"]
            if calado > PERIODO_LIMITE and self.mus[id_mu]["estado"] == "NORMAL":
                self.mus[id_mu]["estado"] = "SEM COMUNICAÇÃO"
                self.mus[id_mu]["grafico"].setTitle(f"{id_mu} SEM COM.")
                for curva in self.mus[id_mu]["curvas"]:
                    curva.setPen('gray')
                print(id_mu, calado)

            linha1 = f"{id_mu} há {calado:.1f}s"

            if self.mus[id_mu]["estado"] == "SEM COMUNICAÇÃO":                        
                linha2 = "—"
            elif len(self.mus[id_mu]["a"]) == 0:
                linha2 = "—"
            else :
                linha2 = f"A = {self.mus[id_mu]["a"][-1]:.2f}A \nB = {self.mus[id_mu]["b"][-1]:.2f}A \nC = {self.mus[id_mu]["c"][-1]:.2f}A"
            self.unifilar.atualizar_mu(id_mu, linha1 + "\n" + linha2)

        for id_chave in self.chaves:
            calado = time.perf_counter() - self.chaves[id_chave]["instante_ultimo_pacote"]
            if calado > PERIODO_LIMITE_CHAVE and self.chaves[id_chave]["estado"] != 'DESCONHECIDA':
                self.chaves[id_chave]['estado'] = 'DESCONHECIDA'
                self.unifilar.atualizar_chave(id_chave, self.chaves[id_chave]['estado'])


        if self.contadores['invalidos'] != self.num_invalidos:
            print("mudou para", self.contadores['ultimo_recusado'])
            self.num_invalidos = self.contadores['invalidos']

        self.redesenhar()

        tipos = ", ".join(f"{tipo}: {n}" for tipo, n in self.contagem_tipos.items()) or "nenhum"
        self.barra.setText(f"inválidos: {self.contadores['invalidos']} │ fila cheia: {self.contadores['fila_cheia']} │ na fila: {self.fila.qsize()} | contagem por tipo: {tipos} | chaves não mapeadas: {", ".join(sorted(self.chaves_nao_mapeadas)) or "nenhuma"}")