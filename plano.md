┌─────────────────────┬─────────────────────────────────────────────────────────────────────┬───────────────┐
│        Etapa        │                                O que                                │  Requisitos   │
├─────────────────────┼─────────────────────────────────────────────────────────────────────┼───────────────┤
│ 0                   │ Estrutura de pastas, venv, git e escolha da biblioteca de interface │ —             │
├─────────────────────┼─────────────────────────────────────────────────────────────────────┼───────────────┤
│ 1                   │ Simulador mínimo: 3 MUs mandando 99/1 a cada 50 ms                  │ 7.4 (parcial) │
├─────────────────────┼─────────────────────────────────────────────────────────────────────┼───────────────┤
│ 2                   │ T_RX: socket, decodificação, carimbo de tempo e fila                │ 6.1, 7.1      │
├─────────────────────┼─────────────────────────────────────────────────────────────────────┼───────────────┤
│ 3                   │ T_GUI: timer de 100 ms e criação automática do gráfico de cada MU   │ 1.1, 1.2, 1.3 │
├─────────────────────┼─────────────────────────────────────────────────────────────────────┼───────────────┤
│ 4 (se sobrar tempo) │ Barra de estado e "sem comunicação" após 1 s                        │ 1.5           │
└─────────────────────┴─────────────────────────────────────────────────────────────────────┴───────────────┘

┌─────────────┬────────────────────────────────────┬─────────────┐
│   Quando    │               O que                │ Requisitos  │
├─────────────┼────────────────────────────────────┼─────────────┤
│ hoje e      │                                    │             │
│ quarta de   │ Etapa 2: T_RX recebendo de verdade │ 6.1, 7.1    │
│ manhã       │                                    │             │
├─────────────┼────────────────────────────────────┼─────────────┤
│ quarta      │ Etapa 3: tela Qt com um gráfico    │ 1.1 a 1.3,  │
│             │ por MU, criado automaticamente     │ 5.1         │
├─────────────┼────────────────────────────────────┼─────────────┤
│             │ Ensaio de rede: simulador num PC e │             │
│ quinta      │  Módulo 3 em outro; firewall e     │ 6.1         │
│             │ bind em 0.0.0.0                    │             │
├─────────────┼────────────────────────────────────┼─────────────┤
│ quinta, se  │ Barra de estado: MUs ativas,       │ 1.5         │
│ sobrar      │ pct/s, descartes                   │ (parcial)   │
│ tempo       │                                    │             │
└─────────────┴────────────────────────────────────┴─────────────┘

1. Quais módulos vão estar na sábado? Principalmente: o Módulo 1 vai mandar MUs reais?
2. Os formatos dos pacotes foram combinados com o grupo? Pelo menos o 99/1 com o Módulo 1. Confirme os nomes dos campos exatamente como na tabela 3.4.2 (idMU, sequencia, rmsA...). Uma letra diferente e a validar() descarta tudo.
3. O Módulo 1 sabe para qual IP e porta mandar?

Cronograma possível

┌─────────┬────────────────────────────────────────────────────────────┬───────────┐
│ Quando  │                           O quê                            │   Req.    │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│ qui     │ commit da etapa 4                                          │ —         │
│ (hoje)  │                                                            │           │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│         │ etapa 5: reconhecer todos os tipos + diagnóstico;          │ 6.1, 7.1, │
│ sex     │ config.json com as portas; simulador gera os outros tipos; │  7.3, 7.4 │
│         │  ensaio de rede                                            │           │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│ sáb     │ mapa com os eventos 102/1, porque o Módulo 5 estará lá à   │ 4.2, 4.3  │
│ manhã   │ tarde                                                      │           │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│ sáb     │ integração                                                 │ —         │
│ tarde   │                                                            │           │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│         │ T_CMD: estado das chaves, comando com confirmação, reenvio │ 3.1 a     │
│ dom     │  a cada 100 ms (até 3 vezes); simulador responde como o    │ 3.3, 6.2  │
│         │ Módulo 6                                                   │           │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│ seg     │ teste com o Módulo 6 + unifilar lido do config.json        │ 2.1, 2.2  │
├─────────┼────────────────────────────────────────────────────────────┼───────────┤
│ seg     │ medições: latência ≤ 200 ms e carga de 10 MUs (T-07);      │ 5.2, 5.3  │
│ noite   │ roteiro da apresentação                                    │           │
└─────────┴────────────────────────────────────────────────────────────┴───────────┘

Figura 2.4.2, máquina de estados -> código

┌──────────────────┬───────────────────────────────────┬────────────────────────────┐
│      Estado      │        Onde está no código        │          Situação          │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│                  │ __main__.py, main(): cria a fila, │ ◐ falta ler o config.json  │
│ E1 Inicialização │  faz o bind, sobe a T_RX e a      │ e desenhar o unifilar e o  │
│                  │ janela                            │ mapa                       │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│                  │                                   │ ✗ hoje, com a porta        │
│ E2 Erro de rede  │ __main__.py:19, no bind           │ ocupada, o programa morre  │
│                  │                                   │ com traceback              │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│                  │ o event loop (app.exec()) entre   │                            │
│ E3 Aguarda       │ os tiques + a T_RX bloqueada no   │ ✔                          │
│                  │ recvfrom                          │                            │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│ E4 Processa a    │ tela.py, tique(), o while         │ ✔ só para o 99/1           │
│ fila             │                                   │                            │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│ E5 Verifica      │ tela.py, tique(), o for id_mu in  │ ✔ MU > 1 s; faltam chave > │
│ tempos limite    │ self.mus                          │  3 s e Módulo 4 > 1,5 s    │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│ E6 Atualiza a    │ tela.py, redesenhar() + setText   │ ✔ só os gráficos           │
│ tela             │ da barra                          │                            │
├──────────────────┼───────────────────────────────────┼────────────────────────────┤
│ E7 Comando de    │ T_CMD                             │ ✗ fica para domingo        │
│ chave            │                                   │                            │
└──────────────────┴───────────────────────────────────┴────────────────────────────┘



Meu ip: 192.168.100.9 172.17.0.1 2804:1e68:c211:d4af:f8d9:6c5c:dfd9:627c 2804:1e68:c211:d4af:a7dc:cfe8:df7:45c0 



VER SÁBADO À TARDE

┌──────────────────────────────┬──────────────────────────────────────────────────────────────────────┐
│             Ver              │                              Significa                               │
├──────────────────────────────┼──────────────────────────────────────────────────────────────────────┤
│ gráfico novo aparece         │ o 99/1 do Módulo 1 chegou e foi entendido                            │
├──────────────────────────────┼──────────────────────────────────────────────────────────────────────┤
│ contagem por tipo sobe       │ os Módulos 2, 4 e 5 chegaram e foram reconhecidos                    │
├──────────────────────────────┼──────────────────────────────────────────────────────────────────────┤
│ inválidos sobe + print no    │ chegou algo com formato diferente: leia o print e compare com a      │
│ terminal                     │ CAMPOS_OBRIGATORIOS                                                  │
├──────────────────────────────┼──────────────────────────────────────────────────────────────────────┤
│ nada muda                    │ o pacote nem chegou: confira IP, porta e sub-rede do lado de quem    │
│                              │ envia                                                                │
└──────────────────────────────┴──────────────────────────────────────────────────────────────────────┘