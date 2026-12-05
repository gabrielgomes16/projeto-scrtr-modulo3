import queue
import time
from collections import deque
from collections import Counter
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel

PERIODO_TIQUE_MS = 100     # req. 5.1
MAX_PONTOS = 60000         # sua resposta 2
JANELA_S = 60              # req. 1.2 (10 a 600 s)
PERIODO_LIMITE = 1

class JanelaPrincipal(QMainWindow):
    def __init__(self, fila, contadores):
        super().__init__()
        self.setWindowTitle("Módulo 3 — Monitoramento")
        self.resize(1000, 700)

        self.fila = fila
        self.contadores = contadores
        self.t0 = time.perf_counter()   # origem do eixo de tempo
        self.mus = {}                   # idMU -> tudo da MU (sua resposta 3)
        self.contagem_tipos = Counter()
        self.num_invalidos = 0

        # layout: barra de texto em cima, gráficos embaixo
        central = QWidget()
        caixa = QVBoxLayout(central)
        self.barra = QLabel("aguardando pacotes…")
        self.graficos = pg.GraphicsLayoutWidget()
        caixa.addWidget(self.barra)
        caixa.addWidget(self.graficos)
        self.setCentralWidget(central)

        # relógio da T_GUI: chama self.tique a cada 100 ms
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tique)
        self.timer.start(PERIODO_TIQUE_MS)

    def criar_mu(self, id_mu):
        """Cria o gráfico e as séries de uma MU nova (req. 1.3)."""
        grafico = self.graficos.addPlot(row=len(self.mus), col=0, title=id_mu)
        grafico.addLegend()
        grafico.showGrid(x=True, y=True)
        grafico.setLabel("bottom", "tempo", units="s")
        grafico.setLabel("left", "corrente RMS", units="A")
        grafico.setDownsampling(auto=True, mode="peak")   # não desenha 60 mil pontos à toa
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

    def redesenhar(self):
        """Entrega as séries ao pyqtgraph. Uma vez por tique, depois de esvaziar a fila."""
        for mu in self.mus.values():
            t = np.fromiter(mu["t"], dtype=float, count=len(mu["t"]))
            for curva, fase in zip(mu["curvas"], ("a", "b", "c")):
                y = np.fromiter(mu[fase], dtype=float, count=len(mu[fase]))
                curva.setData(t, y)
            if len(t):
                mu["grafico"].setXRange(max(0.0, t[-1] - JANELA_S), t[-1], padding=0)

    def tique(self):
        while True:
            try:
                item = self.fila.get_nowait() 
            except queue.Empty: 
                break
            instante, pacote = item

            if pacote['tipo'] == 'MED_PERIODICA':
                id_mu = pacote['idMU']
                if id_mu not in self.mus:
                    self.criar_mu(id_mu)
                self.mus[id_mu]["instante_ultimo_pacote"] = instante
                self.mus[id_mu]["t"].append(instante - self.t0)

                if pacote['estado'] == 'ERRO':
                    self.mus[id_mu]["a"].append(float('nan'))
                    self.mus[id_mu]["b"].append(float('nan'))
                    self.mus[id_mu]["c"].append(float('nan'))
                else:
                    self.mus[id_mu]["a"].append(pacote['rmsA'])
                    self.mus[id_mu]["b"].append(pacote['rmsB'])
                    self.mus[id_mu]["c"].append(pacote['rmsC'])

                if self.mus[id_mu]["estado"] == 'DESCONHECIDA' or self.mus[id_mu]["estado"] == 'SEM COMUNICAÇÃO':
                    self.mus[id_mu]["estado"] = "NORMAL"
                    self.mus[id_mu]["grafico"].setTitle(id_mu)
                    for curva, cor in zip(self.mus[id_mu]["curvas"], ("r", "g", "b")):
                        curva.setPen(cor)
            else:
                self.contagem_tipos[pacote['tipo']] += 1
                
            
        for id_mu in self.mus:
            calado = time.perf_counter() - self.mus[id_mu]["instante_ultimo_pacote"]
            if calado > PERIODO_LIMITE and self.mus[id_mu]["estado"] == "NORMAL":
                self.mus[id_mu]["estado"] = "SEM COMUNICAÇÃO"
                self.mus[id_mu]["grafico"].setTitle(f"{id_mu} SEM COM.")
                for curva in self.mus[id_mu]["curvas"]:
                    curva.setPen('gray')
                print(id_mu, calado)

        if self.contadores['invalidos'] != self.num_invalidos:
            print("mudou para", self.contadores['ultimo_recusado'])
            self.num_invalidos = self.contadores['invalidos']

        self.redesenhar()
        self.barra.setText(f"inválidos: {self.contadores['invalidos']} │ fila cheia: {self.contadores['fila_cheia']} │ na fila: {self.fila.qsize()} | contagem por tipo: {self.contagem_tipos}")