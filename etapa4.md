Etapa 4 (req. 1.5, cenário 6)

Objetivo: quando uma MU passa mais de 1 s sem mandar pacote, o gráfico dela fica cinza. Quando os pacotes voltam, ela volta ao normal.

Resultado esperado: você para uma MU no simulador, e a marcação aparece entre 1,0 e 1,2 s depois.

1. O que guardar. Para saber há quanto tempo uma MU está calada, o que precisa ficar guardado na entrada dela em self.mus, e em que momento esse valor é atualizado? Qual relógio usar para comparar? Lembre que o instante vem do perf_counter().

 R: Um parâmetro que guardaria o valor de tempo e esse valor seria atualizado conforme chegasse o próximo pacote. Sobre o relógio, ele seria calculado da seguinte forma:

 tempo calado de uma MU  =  time.perf_counter()  −  instante # agora - chegada do pacote


2. Onde verificar. A verificação fica na T_RX ou no tique? Releia a tabela 3.4.1, passo 3. Pense também no que a T_RX está fazendo quando uma MU para de mandar pacotes.

 R: A verificação ficaria no tique, na T_GUI, ela que fará a gerência de MUs e conforme o passo 3, se passou mais de 1s sem pacote, estado = SEM COMUNICAÇÃO. 
 Quando a MU para de mandar, a T_RX fica bloqueada no recvfrom, esperando um pacote. Ela só acorda quando chega algum pacote. Se todas as MUs pararem, ela nunca acorda, e portanto nunca perceberia a ausência. Quem acorda sozinho a cada 100 ms é o tique.

3. Por que 1,0 a 1,2 s, e não exatamente 1 s? O tique roda a cada 100 ms, e a parcela L3 da tabela 3.5.2 diz quanto o timer pode variar. Faça a conta do pior caso, entre o momento em que a MU passa de 1 s calada e o tique que percebe isso.

 R: No pior caso o tempo de atraso pode chegar a aproximadamente 1s e 16ms(L3) + a espera pelo próximo ciclo de tela de 100ms. O resultado é 1,116s que está dentro do intervalo de 1,2s.

 O que garante que a marcação nunca aparece antes de 1,0 s é fazer if tempo > 1

4. Ida e volta. Pela figura 2.4.3, quais estados uma MU pode ter, e o que faz ela sair de SEM COMUNICAÇÃO? Precisa de um campo de estado, ou dá para decidir só pelo tempo?

 R: Pela figura, a MU pode ter quatro estados: NORMAL(quando está tudo certo), SEM COMUNICAÇÃO(quando o pacote não chega mesmo após 1s), EM EVENTO(quando chega um pacote 99/2) e DESCONHECIDO(quando o pacote ainda não foi identificado) . Para sair do SEM COMUNICAÇÃO, deve-se receber o pacote. 
 Precisa de um campo de estado, pois assim é possível alterar as informações do gráfico, deixando-o cinza e com o registro do alarme. O alarme seria acionado apenas quando ocorre mundança do valor da chave estado.
 No caso de DESCONHECIDA não precisa de campo, pois "a MU ainda não está em self.mus" já é esse estado.
 Os estados que não são tratados nessa etapa sõa o EM EVENTO e DESCONHECIDO, pois o que está sendo analisado é a questão de tempo calado dos MU que causa a mudança do estado, da cor do gráfico e do alarme.

 