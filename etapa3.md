ETAPA 3 - A tela

    1. O consumidor de teste vira o "tique" do QTimer. Que parte do código dele continua igual e o que muda? Pense no time.sleep(1): ele pode continuar existindo na thread da interface? Por quê?

    R: O time.sleep(1) deve sair, pois a T_GUI é a thread principal que fará os desenhos dos gráficos, se ela dormir, o event loop fica parado e a janela inteira congela, não redesenha, não responde a clique e não deixa arrastar nem fechar.
    O que continua é parte do get_nowait/queu.Empty. O que sai é a contagem por_mu, o que entrará no lugar é acrescentar o ponto na série da MU. 
    Quem faz a chamada é o Qtimer, fazendo com que fique desnecessário o uso do while True externo.

    2. Cada MU precisa guardar a sua série histórica, com no máximo 10 min por MU (req. 1.4). Que estrutura guarda "os últimos N pontos" e descarta os mais velhos sozinha? Quanto vale N? Pesquise collections.deque(maxlen=...).

    R: A estrutura collections.deque(maxlen=N), pode fazer esse papel, pois ela cria uma fila de duas pontas com tamanho máximo N que descarta automaticamente o item da extremidade oposta quando a capacidade é atingida.
    Se uma MU mandasse um ponto a cada 10 ms durante 10 min, ela precisaria guardar 60mil pontos. Sendo assim, o maxlen=60000

    3. Como o tique descobre que uma MU é nova e precisa ganhar um gráfico (req. 1.3, cenário 2)?
    
    R: Deve-se fazer um dicionário que dure o programa inteiro com uma entrada para cada MU já vista. Assim, caso o MU do pacote ainda não está nele, cria-se o novo gráfico e adiciona esse MU ao dicionário. O valor de cada entrada do dicionário não é só um "visto". É tudo daquela MU, o gráfico e as séries dela. Assim o tique acha a série certa com self.mus[id_mu]


