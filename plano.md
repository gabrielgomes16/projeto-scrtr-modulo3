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

1. Quais módulos vão estar na sexta? Principalmente: o Módulo 1 vai mandar MUs reais?
2. Os formatos dos pacotes foram combinados com o grupo? Pelo menos o 99/1 com o Módulo 1. Confirme os nomes dos campos exatamente como na tabela 3.4.2 (idMU, sequencia, rmsA...). Uma letra diferente e a validar() descarta tudo.
3. O Módulo 1 sabe para qual IP e porta mandar?