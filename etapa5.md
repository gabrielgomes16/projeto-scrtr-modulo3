Etapa 5, passo B: uma pergunta só (STR, opção C)

Hoje, o  tique faz isto com todo pacote que sai da fila:
id_mu = pacote['idMU']
... pacote['rmsA'] ...

Quando você fizer o passo C, a validar() vai deixar passar um ALARME_CEP do Módulo 5. Olhe a tabela 3.4.8 e responda:

1. Esse pacote tem idMU? O que acontece no tique quando ele chegar? Lembre da lição da etapa 4 sobre exceção dentro do tique.

R: Esse pacote não tem idMU, quando ele chegar no tique, o que acontece é o seguinte:
    1. O ALARME_CEP saiu da fila, e o pacote['idMU'] estourou um KeyError.
    2. O resto do tique foi abandonado: o 99/1 que vinha atrás ficou na fila, o redesenhar não rodou e a barra não atualizou.
    3. O ALARME_CEP foi perdido, porque já tinha saído da fila.


2. Então, antes do id_mu = ..., o tique precisa perguntar o quê sobre o pacote? Essa é a "separação pelo tipo" do req. 6.1.

R: Ele precisa perguntar qual o tipo do pacote

3. Por enquanto, os tipos que não são 99/1 só precisam ser contados, um contador por tipo, e mostrados na barra. Que estrutura conta "quantos de cada tipo"? Você já usou uma igual no por_mu, na etapa 2.

R: Utiliza-se a estrutura Counter()

Passo D: o diagnóstico (uma pergunta)

 Corrigir o TRIP foi fácil porque você tem o TR. Hoje à tarde, você vai ver só inválidos: 37 e não vai saber o que chegou. A ideia é mostrar o conteúdo do último pacote recusado e de quem ele veio. A variável origem do recvfrom já tem o IP e a porta de quem mandou.

 A pergunta é onde mostrar isso:
 - (a) um print(origem, dados) direto na laco_rx, a cada pacote recusado;
 - (b) a laco_rx só guarda o último recusado (por exemplo, num campo novo do dicionário contadores), e o tique mostra o que estiver guardado.

 Pense em duas coisas: qual é a thread "urgente" da figura 2.4.1, a que não pode se atrasar, e o que acontece com a (a) se um módulo mandar 1.280 pacotes/s num formato errado, como uma MU em evento?

 R: A thread urgente é a T_RX. Caso o módulo mandar num formato errado, o pacote não será validado e por conta disso, nada será printado.

 Cada print é I/O, escrever no terminal, e o terminal pode ser lento. Se chegarem 1.280 pacotes/s com formato errado, a T_RX passa a maior parte do tempo imprimindo em vez de voltar ao recvfrom. O buffer do socket enche, e o sistema operacional descarta pacotes em silêncio, sem passar pelo seu contador de inválidos nem pelo de fila cheia. Por isso, é melhor utilizar a opção b.

┌──────────────────────────────┬───────────────────────────┬──────────────────────────────────────────────┬────────────┐
│                              │           Onde            │                   Valores                    │   Quem     │
│                              │                           │                                              │   define   │
├──────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────┼────────────┤
│ estado da MU, visto pelo     │ self.mus[id_mu]['estado'] │ DESCONHECIDA, NORMAL, SEM COMUNICAÇÃO (fig.  │ o seu      │
│ Módulo 3                     │                           │ 2.4.3)                                       │ tique      │
├──────────────────────────────┼───────────────────────────┼──────────────────────────────────────────────┼────────────┤
│ estado que a MU informa      │ pacote['estado']          │ NORMAL ou ERRO (tab. 3.4.2)                  │ o Módulo 1 │
└──────────────────────────────┴───────────────────────────┴──────────────────────────────────────────────┴────────────┘