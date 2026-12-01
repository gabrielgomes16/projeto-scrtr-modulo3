Objetivo: criar modulo3/recepcao.py com a thread que segue o algoritmo da tabela 3.4.1 ("Recepção"):
- escuta a porta 5002;
- carimba o instante de chegada;
- decodifica e valida;
- coloca o pacote na fila.

1. O bind. O simulador só faz sendto(), mas quem recebe precisa fazer bind((endereço, porta)). Qual endereço usar: "127.0.0.1", "0.0.0.0" ou ""? Releia a seção 2.5. Os Módulos 2, 4, 5 e 6 mandam por broadcast, de outras máquinas. Qual dessas opções deixaria esses pacotes chegarem?

R: Como os módulos 2,4,5 e 6 mandam por boradcast, o endereço é 0.0.0.0 que significa "todas as interfaces de rede dessa máquina". O 127.0.0.1 só aceita pacotes dessa máquina 

2. O carimbo de tempo. Por que o instante de chegada é guardado na T_RX, logo depois do recvfrom(), e não na T_GUI quando ela tira o pacote da fila? Pense em qual requisito precisa desse instante (5.2) e no que o pacote fica fazendo entre a fila e a tela (parcela L2).

chega no PC ──── espera na fila ──── T_GUI tira ──── desenha ──── aparece na tela
    t1           (até 100 ms, L2)        t2         (≈30 ms, L5)        t3

R: O carimbo de tempo acontece do t1, tendo que ser menor do 200ms. Caso o carimbo fosse feito na T_GUI, o instante seria o 2 e, com isso, o tempo de chegada ai PC e de espera na fila não seriam medidos. Dessa forma, a medição sairia otimista, pois não conseguiria pegar um caso real de 250ms, o tempo sempre seria menor do que isso, fazendo com que estouros não sejam percebidos.

3. O que é um pacote inválido (req. 7.1)? Liste os casos que a T_RX precisa recusar sem travar, partindo dos bytes crus: bytes que não são texto, texto que não é JSON, JSON sem tipo... Até onde vai a lista? E o que a T_RX faz com um pacote inválido?

R: O pacote inválido é aquele que não é reconhecido pelo T_RX, quando o T_RX recebe um pacote desse, ele o descarta e faz a contagem dos pacotes descartados através de uma variável e que será apresentado na barra de estado. As causas podem ser:
 - bytes que não são texto
 - texto que não é JSON
 - JSON não é um dicionário
 - JSON sem tipo
 - JSON tem tipo, mas não é nenhum tipo conhecido
 - JSON não possui todos os campos obrigatórios
 - JSON tem valores que estão atribuidos a tipos que não são conhecidos, como um valor int em uma chave que só aceita str

4. A fila cheia. O TR diz "se cheia, contar descarte" (tabela 3.4.1, passo d). A queue.Queue tem put() e put_nowait(). Qual dos dois a T_RX deve usar e por quê? Pense no que acontece com os pacotes seguintes se a T_RX ficar bloqueada.

R: O T_RX deve usar o put_nowait() que insere o item se houver espaço ou lança queue.Full imediatamente se a fila estiver cheia, sem bloquear. Se a T_RX ficar bloqueada os pacotes seguintes que chegam seriam perdidos em silêncio, nem tendo a possibilidade de se contar o descarte.

- O buffer de 1024 bytes: escreva o que acontece com um datagrama maior, no Linux (corta em silêncio, e o JSON fica quebrado) e no Windows (dá um OSError). No Windows, esse erro mataria a thread. O 1024 basta para o 99/1, mas qual é o tamanho seguro?

R: Pesquisei e vi que os dois aceitam até 64KB

- Monotonic ou perf_counter: veja a seção 3.6.

R: De acordo com o documento, é utilizado o time.perf_counter()