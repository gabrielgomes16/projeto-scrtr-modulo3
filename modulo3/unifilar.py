"""Unifilar desenhado a partir do circuito do config.json.

Este arquivo só desenha. Quem decide O QUE mostrar é a tela, no tique:
    unifilar.atualizar_mu(id_mu, texto)          texto livre (até 3 linhas)
    unifilar.atualizar_chave(id_chave, estado)   "ABERTA", "FECHADA" ou "DESCONHECIDA"
    unifilar.chaves                              dicionário idChave -> desenho (as chaves do config)
    ao_clicar_chave(id_chave)                    função da tela, chamada no clique numa chave
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (QGraphicsEllipseItem, QGraphicsRectItem, QGraphicsScene,
                               QGraphicsSimpleTextItem, QGraphicsView)

LARGURA_ALIM = 220                  # espaço horizontal de cada alimentador
TAM_CHAVE = 32
Y_BARRA, Y_CHAVE, Y_MU = 70, 120, 215
FUNDO = QColor(215, 215, 215)       # cinza: cor forte fica só para alarme (ISA-101)

# forma + texto, não só cor (fechada = cheia, aberta = vazia, desconhecida = tracejada)
ESTILO_CHAVE = {
    "FECHADA":      ("F", QColor(50, 50, 50), Qt.SolidLine,  QColor("white")),
    "ABERTA":       ("A", QColor("white"),    Qt.SolidLine,  QColor("black")),
    "DESCONHECIDA": ("?", FUNDO,              Qt.DashLine,   QColor("black")),
}


class _Chave(QGraphicsRectItem):
    """Quadrado da chave; repassa o clique para a tela."""
    def __init__(self, id_chave, x, y, ao_clicar):
        super().__init__(x - TAM_CHAVE / 2, y, TAM_CHAVE, TAM_CHAVE)
        self.id_chave = id_chave
        self.ao_clicar = ao_clicar
        self.letra = QGraphicsSimpleTextItem("", self)
        self.letra.setFont(QFont("Sans", 13, QFont.Bold))
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(f"{id_chave}: clique para comandar")

    def mudar(self, estado):
        letra, fundo, traco, cor_letra = ESTILO_CHAVE.get(estado, ESTILO_CHAVE["DESCONHECIDA"])
        self.setBrush(QBrush(fundo))
        self.setPen(QPen(QColor("black"), 2, traco))
        self.letra.setText(letra)
        self.letra.setBrush(QBrush(cor_letra))
        r, b = self.rect(), self.letra.boundingRect()
        self.letra.setPos(r.center().x() - b.width() / 2, r.center().y() - b.height() / 2)

    def mousePressEvent(self, evento):
        self.ao_clicar(self.id_chave)


class Unifilar(QGraphicsView):
    def __init__(self, circuito, ao_clicar_chave):
        self.cena = QGraphicsScene()
        super().__init__(self.cena)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(FUNDO)
        self.chaves = {}         # idChave -> _Chave
        self.textos_mu = {}      # idMU -> texto ao lado do ativo

        alims = circuito["alimentadores"]
        largura = LARGURA_ALIM * len(alims)
        caneta = QPen(QColor("black"), 2)
        cx = largura / 2

        # fonte -> barramento
        fonte = QGraphicsEllipseItem(cx - 18, 0, 36, 36)
        fonte.setPen(caneta)
        self.cena.addItem(fonte)
        self._texto(circuito["fonte"], cx + 24, 8, negrito=True)
        self.cena.addLine(cx, 36, cx, Y_BARRA, caneta)
        self.cena.addLine(15, Y_BARRA, largura - 15, Y_BARRA, QPen(QColor("black"), 6))
        self._texto(circuito["barramento"], 15, Y_BARRA - 24)

        # um alimentador por coluna: linha, chave (se houver) e a caixa da MU
        for i, alim in enumerate(alims):
            x = LARGURA_ALIM * (i + 0.5)
            self.cena.addLine(x, Y_BARRA, x, Y_MU, caneta)
            self._texto(alim["nome"], x + 8, Y_BARRA + 6, negrito=True)
            if alim["chave"] is not None:
                ch = _Chave(alim["chave"], x, Y_CHAVE, ao_clicar_chave)
                ch.mudar("DESCONHECIDA")
                self.cena.addItem(ch)
                self._texto(alim["chave"], x + TAM_CHAVE / 2 + 6, Y_CHAVE + 7)
                self.chaves[alim["chave"]] = ch
            self.cena.addRect(x - 95, Y_MU, 190, 66, caneta, QBrush(QColor(235, 235, 235)))
            self.textos_mu[alim["mu"]] = self._texto(f"{alim['mu']}\n—", x - 88, Y_MU + 4)

        self.setSceneRect(0, -5, largura, Y_MU + 75)
        self.setFixedHeight(Y_MU + 95)

    def _texto(self, texto, x, y, negrito=False):
        item = self.cena.addSimpleText(texto, QFont("Monospace", 9, QFont.Bold if negrito else QFont.Normal))
        item.setPos(x, y)
        return item

    def atualizar_mu(self, id_mu, texto):
        if id_mu in self.textos_mu:          # MU fora do config: ignora aqui 
            self.textos_mu[id_mu].setText(texto)

    def atualizar_chave(self, id_chave, estado):
        if id_chave in self.chaves:
            self.chaves[id_chave].mudar(estado)