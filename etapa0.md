1. Qual biblioteca de interface? Use três critérios que o próprio TR impõe:
   - A tabela 3.5.2 (parcela L5) reserva 30 ms para redesenhar até 10 gráficos a cada ciclo. Que biblioteca de gráficos aguenta isso?
   - A figura 3.1.1 diz "Mapa (Leaflet)". O Leaflet é JavaScript. Como ele entra numa aplicação Python de desktop?
   - A seção 1.3 pede Windows e Linux.
   Onde procurar: compare Tkinter + matplotlib, PySide6/PyQt + pyqtgraph e uma página web servida pelo Python. Não precisa de um texto longo; uma linha de prós e contras para cada uma basta.

 R: 
                       Tk+matplotlib   Qt+pyqtgraph   Web
30 ms p/ 10 gráficos       Não             Sim        Sim
Leaflet (JS)               Não             Sim        Sim
Windows + Linux            Sim             Sim        Sim

Qt:   UDP → T_RX → fila → T_GUI (mesmo processo) → widget

Web:  UDP → T_RX → fila → servidor → HTTP → navegador (outro processo) → Leaflet/gráfico
                                                │
             clique em "Abrir CH-03" ───────────┘ volta por onde até a T_CMD?

Depois responda, comparando com a figura 2.4.1 e a tabela 3.5.2:
- Quantas peças novas aparecem? R: 2
- Que parcela nova entra no orçamento de 200 ms? R: tempo de polling + WebSocket fazem com o orçamento seja ultrapassado
- A arquitetura do TR continua valendo como está escrita? R: Não, ela teria que ser adapatada caso essa alternativa seja escolhida

Escolha Qt+pyqtgraph, pois ela atente a todos os requisitos que o TR impõe. O web não é uma boa escolha, pois ele precisaria de 2 peças novas(HTTP e Servidor) que gastariam um tempo de polling de 2s e de latência com média de 5s, além do tempo de WebSocket, fazendo com o que o parcela nova de tempo ultrapasse o orçamento de 200ms. Dessa forma, o Qt+pyqtgraph:

- Velocidade real nos gráficos: O PyQtGraph consegue atualizar 10 gráficos em menos de 5 a 10 ms se você passar arrays NumPy pré-alocados (buffer circular), deixando folga dentro da janela de 30 ms. A medir na etapa 3 com time.perf_counter().

- Mapa fluido sem servidor externo: Com QWebEngineView, você carrega o HTML/JS do Leaflet direto do disco (ou recursos embutidos) e envia coordenadas GPS/marcadores do Python direto para funções JS via page().runJavaScript().

2. Por que a T_GUI precisa ser a thread principal (figura 2.4.1), e por que a T_RX não pode desenhar direto na tela? Pense no que acontece se duas threads mexerem no mesmo widget.

 R: A T_GUI é quem desenha os gráficos, unifilar e mapa, assim, T_RX não pode desenhar direto na tela, pois se a mesma rotina recebesse os pacotes e desenhasse a tela, durante um desenho demorado os pacotes que chegassem poderiam ser perdidos.

 Quais threads podem mexer num widget? E qual thread executa o event loop (mainloop() / app.exec())?
 R: Apenas a thread principal (GUI thread) pode criar, modificar ou destruir um widget, e é exatamente essa mesma thread que executa o event loop (app.exec()).
