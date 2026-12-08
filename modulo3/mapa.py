"""Mapa de Uberlândia : QWebEngine + Leaflet + OpenStreetMap.

Este arquivo só DESENHA. Quem decide O QUE desenhar é a tela, no tique:
    mapa.criar_alarme(id_alarme, lat, lon, raio_m, texto)       círculo novo
    mapa.atualizar_alarme(id_alarme, lat, lon, raio_m, texto)   muda um círculo que já existe
    mapa.remover_alarme(id_alarme)                              apaga o círculo
"""
import json
from pathlib import Path
from PySide6.QtCore import QTimer, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
import math

PAGINA = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>LEAFLET_CSS</style>
<script>LEAFLET_JS</script>
<style>html, body, #mapa { height: 100%; margin: 0; background: #d7d7d7; }</style>
</head><body><div id="mapa"></div><script>
var mapa = L.map('mapa').setView(CENTRO, ZOOM);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',
            {maxZoom: 19, attribution: '&copy; OpenStreetMap'}).addTo(mapa);
var circulos = {};                       // idAlarme -> círculo
// Rótulo fixo só nas áreas grandes (alimentador 850 m e subestação 3400 m), que são poucas.
// Quarteirão e trafo, que vêm às dezenas, mostram o texto só com o mouse em cima (ISA-101: detalhe sob demanda).
var RAIO_ROTULO_FIXO = 850;
function criar(id, lat, lon, raio, texto) {
    circulos[id] = L.circle([lat, lon], {radius: raio, color: 'red', fillOpacity: 0.3})
        .addTo(mapa).bindTooltip(texto, {permanent: raio >= RAIO_ROTULO_FIXO, direction: 'top', sticky: raio < RAIO_ROTULO_FIXO});
}
function atualizar(id, lat, lon, raio, texto) {
    var c = circulos[id];
    c.setLatLng([lat, lon]); c.setRadius(raio); c.setTooltipContent(texto);
}
function remover(id) { mapa.removeLayer(circulos[id]); delete circulos[id]; }
</script></body></html>"""

# Cidade sintética do M5 (TR-05; common/niveis.hpp): 20 x 15 km, em metros; x para leste.
# O centro da cidade é desenhado no centro do mapa do config.json.
CENTRO_CIDADE_M = (10000.0, 7500.0)
M_POR_GRAU = 111_320          # metros em 1 grau de latitude
Y_PARA_BAIXO = True

PASTA_LEAFLET = Path(__file__).parent / "leaflet"
LEAFLET_CSS = (PASTA_LEAFLET / "leaflet.css").read_text(encoding="utf-8")
LEAFLET_JS = (PASTA_LEAFLET / "leaflet.js").read_text(encoding="utf-8")

class Mapa(QWebEngineView):
    def __init__(self, centro, zoom):
        super().__init__()
        self.centro = centro
        self.pronto = False
        self.pendentes = []              # chamadas JavaScript esperando para ir de uma vez
        self.agendado = False            # já há um envio marcado para o fim deste tique?
        self.loadFinished.connect(self._carregou)
        html = PAGINA.replace("CENTRO", json.dumps(centro)).replace("ZOOM", str(zoom))
        # o Leaflet entra DEPOIS do CENTRO/ZOOM, para essas trocas não mexerem no código dele
        html = html.replace("LEAFLET_CSS", LEAFLET_CSS).replace("LEAFLET_JS", LEAFLET_JS)
        self.setHtml(html, QUrl("https://localhost/"))   # base https: os tiles podem ser baixados

    def _carregou(self, ok):
        self.pronto = True
        self._descarregar()

    def _js(self, funcao, *args):
        # Não chama o JavaScript na hora: junta as chamadas e manda todas de uma vez quando o tique
        # terminar (singleShot(0) roda logo depois que o Qt volta ao laço de eventos).
        # Uma rajada de 1000 alarmes vira 1 runJavaScript, e não 1000.
        self.pendentes.append(f"{funcao}({', '.join(json.dumps(a) for a in args)});")
        if self.pronto and not self.agendado:
            self.agendado = True
            QTimer.singleShot(0, self._descarregar)

    def _descarregar(self):
        self.agendado = False
        if self.pendentes:
            self.page().runJavaScript("\n".join(self.pendentes))
            self.pendentes.clear()

    def criar_alarme(self, id_alarme, lat, lon, raio_m, texto):
        self._js("criar", id_alarme, lat, lon, raio_m, texto)

    def atualizar_alarme(self, id_alarme, lat, lon, raio_m, texto):
        self._js("atualizar", id_alarme, lat, lon, raio_m, texto)

    def remover_alarme(self, id_alarme):
        self._js("remover", id_alarme)

    def metros_para_latlon(self, x, y):
        lat0, lon0 = self.centro
        sinal = -1 if Y_PARA_BAIXO else 1       
        lat = lat0 + sinal * (y - CENTRO_CIDADE_M[1]) / M_POR_GRAU
        lon = lon0 + (x - CENTRO_CIDADE_M[0]) / (M_POR_GRAU * math.cos(math.radians(lat0)))
        return lat, lon