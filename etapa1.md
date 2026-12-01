Etapa 1: simulador mínimo (req. 7.4, parcial)
Objetivo: um script que finge ser 3 MUs do Módulo 1 e manda um pacote 99/1 a cada 50 ms para a porta UDP 5002.

    1. Mesmo processo ou separado? Você decidiu que o código em uma aplicação só. O simulador deve rodar dentro do processo do Módulo 3, ou como um script à parte, no mesmo repositório? Pense no que ele está imitando (outras máquinas da rede) e no plano de testes 3.6.
    R: Um processo separado, pois o simulador não importa nada do módulo3 e vice-versa.

    2. O pacote. Escreva à mão o JSON de um 99/1 da MU-01 com 1 A nas três fases, usando a tabela 3.4.2. Depois responda: o sendto() aceita esse dicionário direto? Se não, o que precisa acontecer com ele antes?
    R: 
    JSON
    {
        "tipo" : "MED_PERIODICA",
        "idMU" : "MU-01",
        "sequencia" : 2,
        "estado" : "NORMAL",
        "rmsA" : 1.0,
        "rmsB" : 1.0,
        "rmsC" : 1.0
    }

    O sendto() não aceita dicionário direto. A função exige que o formato esteja em bytes. É preciso serializá-lo e depois codificá-lo para bytes.


    3. Uma thread por MU ou um laço só? Para 3 MUs a cada 50 ms, qual opção você escolhe e por quê?
    R: Um laço só, considerando o tempo do TR de 0,05ms, o tempo que seria gasto para 3 MUs seria de 0,15ms, bem abaixo dos 50ms.
       O Python GIL é uma trava de segurança(mutex) que garante que apenas uma thread execute por vez. Além disso, o GIL é liberado enquanto a thread espera I/O, o recvfrom(), o sendto() e o time.sleep() soltam a trava enquanto esperam. Dessa forma, em código python(CPU) só pode ser utilizado uma thread por vez, mas caso as threads estejam esperando por I/0, elas esperam ao mesmo tempo, sem atrapalhar umas às outras.

    4. O período de 50 ms. Considere um laço que faz enviar(); time.sleep(0.05). Em 60 s, ele manda exatamente 20 pacotes por segundo por MU? Pense no tempo que o enviar() gasta e na precisão do sleep (reveja a parcela L3 da tabela 3.5.2). Se não manda, como corrigir? Pesquise "drift" em laços periódicos e compare time.sleep com o cálculo de um próximo instante a partir de time.monotonic().
    R: Em 60s, ele não manda, devido ao tempo ele gasta para enviar e o atraso do sleep, o que gera drift que é um desvio acumulado que acontece quando um laço periódico usa um intervalo de pausa, fazendo com que o tempo de execução da própria tarefa se some ao tempo de espera e atrase progressivamente todas as execuções futuras. 

    Rodando uma versão com o time.sleep e outra com o time.monotonic() por 60s, temos a seguinte tabela:

    ┌──────────────────────┬───────────┬─────────────────────────┐
    │        Versão        │ Pacotes/s │         Por MU          │
    ├──────────────────────┼───────────┼─────────────────────────┤
    │ time.sleep           │ 59.55     │ 19,85 ← ainda tem drift │
    ├──────────────────────┼───────────┼─────────────────────────┤
    │ time.monotonic       │ 60.00     │ 20,00 ✔                 │
    └──────────────────────┴───────────┴─────────────────────────┘

    Dessa forma, utilizando o time.monotonic() e dormindo até um instante fixo da grade(proximo_disparo += PERIODO) em vez de durmir uma duração fixa faz com que o problema de drift seja resolvido.