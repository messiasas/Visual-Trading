# Módulo 7 · Candles

## Referências do usuário · 17 prints externos

### Decisões após a primeira série

Para a estratégia, prevalecem a explicação mais recente do usuário e estes exemplos. As observações do professor permanecem como referência. A cor da vela fechada, por si só, não veta uma compra após vermelho ou venda após verde. Manter todos os padrões e priorizar estrela, pião e martelos. Preservar o veto contra a tendência M1.

- Exigir evidência de fraqueza ou exaustão na chegada. O histórico de respeitos sozinho não basta. Em especial, 1 e 13 ilustram localização, sem aprovação automática da entrada. Se a leitura for inconclusiva, aguardar na simulação.
- Diagonais dos exemplos 4–6 e 15. Um primeiro corte pode abrir estudo de RRC. Dois corpos distintos que entrelacem a mesma linha de forma significativa, mesmo separados, invalidam a referência. Pavio ou pequeno excesso no retorno não contam como novo corte significativo. Não confundir perda da função original com descarte definitivo da linha.
- Pavio nos exemplos 2–3. Nos primeiros 30 s, o usuário busca proximidade do limite externo roxo ou passagem além, com preferência por maior afastamento da linha azul. Só cruzar a azul é insuficiente. Para LTA, observar o lado inferior. A preferência não comprova eficácia. Sem exigir recuo prévio como gatilho.

Primeiro validar a seleção da região e o contato. Calibrar o que é excesso significativo com exemplos aceitos e rejeitados, sem fixar distância em pixels. Em analysis/linhas.py um único excesso acima da margem já pode identificar rompimento recente. Isso não equivale à contagem de dois cortes. Em seguida comparar o fluxo, depois revisar filtros de Testes. Decisões ainda não aplicadas ao código.

Primeira série M1 em ordem, com predominância de tendências. As setas podem marcar a abertura seguinte. A cor final dessa vela ainda era desconhecida. Os pares 2/3 e 7/8 mostram o mesmo trecho em cada par. 10/11 compartilham histórico com alvos diferentes. Manter trechos relacionados juntos em futuras comparações.

| Prints | Leitura do usuário |
|---|---|
| 1 | Venda simulada na abertura sobre LTB após três contatos anteriores, sem padrão obrigatório. |
| 2–3 | Muitos pavios tornam o pequeno corpo ambíguo. Linha pelos corpos e limite externo pelos pavios anteriores. Estudar passagem acima da LTB durante a vela. |
| 4 e 6 | RRC diagonal da antiga LTA vista por baixo. Distinguir retorno do corpo na linha e passagem intravela. Em 4 há dois testes e incerteza com doji. |
| 5 | Vermelha indica possibilidade de pavio na LTA. Na amarela, cruzamento e retorno por corpos invalidam a linha para o usuário. Excluir azuis mesmo com reação. |
| 7–9 | Aberturas na LTB em 7 e 8, com rompimento posterior em 8. Em 9 há forma de martelo verde na linha antes da seta de venda. |
| 10–11 | Resistência horizontal admite estudo de corpo e pavio. Na LTA há duas aberturas de interesse após venda. |
| 12 | Forma de estrela em suporte insuficiente para contrariar tendência M1. |
| 13–14 | Fechamento vendedor na LTA. Em 14, sombra inferior passa e corpo volta. |
| 15 | Reteste da LTA rompida. Separar fechamento na linha da vela apontada que a atravessa. Volume ausente. |
| 16 | Pião de fundo e dois testes posteriores sem passagem suficiente para entrada de pavio. |
| 17 | Corpo comprador volta à resistência após máxima acima. |

**Hipóteses visuais com base na aula 1.3 do módulo 6.** Em 7, impulso isolado e depois dois corpos verdes semelhantes. Em 13, venda persistente com pausas. Em 17, expansão final após passos menores, possível exaustão sem confirmação. Comparar 1 e 8 para evitar classificar pelo desfecho. Em entrada.estudar o fluxo exclui a formação, o que pode separar o último impulso da aproximação. Avaliar ambos em separado. A observação de cor da aula 2 do módulo 7 se refere ao martelo em suporte.

**Pendente.** Contrastar com rejeições do app. Para pavio, registrar instante da passagem na vela ativa e eventual recuo posterior separadamente. Janela dos primeiros 30 s relatada pelo usuário, sem verificação temporal nos prints. Nenhuma mudança em sinais ou Testes.

## Aplicação experimental no M1

### Sequência do painel solicitada pelo usuário

Gráfico MÉDIO ou BOM libera Tendência. ALTA, BAIXA ou LATERAL liberam Região. Sem região definida, a leitura para nesse quadro e os dados de Candle fechado e Entrada são limpos. O retorno da região permite observar novamente o candle fechado, sem gerar entrada retroativa. Por decisão de interface, Sem padrão encerra a sequência em Candle fechado. AGUARDAR fica reservado aos padrões identificados sem entrada liberada. Os filtros de Testes respeitam os mesmos limites.

### Critérios da simulação

O usuário autorizou os oito ajustes e escolheu o nome Entrada para a vela em que se simula COMPRA ou VENDA. Candle fechado descreve a formação anterior. A abertura precisa ser observada na virada, com gráfico MÉDIO ou BOM e concordância entre tendência e pivôs M1. Iniciar a captura no meio da vela não gera entrada retroativa.

Na aula 2, o professor espera no martelo vermelho e exemplifica compra com martelo verde após perda de força. A aplicação inversa à estrela cadente vermelha na resistência é hipótese. Engolfos, estrelas da manhã e da tarde e martelo com pião também têm direção. Harami, doji e pião isolados ficam em observação.

As condições numéricas são escolhas experimentais. A região deve existir antes do padrão, com pelo menos 30 candles anteriores para análise. O corpo deve alcançar a faixa sem fechamento rompendo, com chegada compatível, região média ou forte e sem fluxo forte ou crescente. Abertura distante mais de 35% da altura mediana do fechamento anterior ou obstáculo à frente a menos de uma altura mediana bloqueiam a simulação. Qualidade favorável descreve a formação e pode coexistir com AGUARDAR.

As referências incluem extremos de candles-chave já confirmados, linhas, horizontais e canal. A análise considera espaçamento dos toques, reações e confluências. Força, impulsão, exaustão e gap de medida servem à leitura e aos testes. A região acompanhada no preço atual pode diferir da região testada pelo candle fechado. Mantidos o RRC com afastamento e retorno e o foco em M1, sem ampliar zonas H4.

## Cor do candle de sinal · comparação encontrada na aula 2

**Critério antecipado pelo usuário.** Ele dá preferência ao candle de sinal da mesma cor que a vela anterior, acompanhando o movimento que chega à região. No exemplo de venda chegando ao suporte, busca um sinal vermelho que antecipe o respeito. Um martelo verde ou a presença de uma estrela da manhã, por si só, não qualificam a entrada segundo essa leitura.

**Aula 2, 04:23–06:33.** No exemplo de martelo em suporte, o professor compara a cor com a direção da queda. Ele espera no vermelho e considera a compra no verde após perda de força. O usuário foi avisado. Acompanhar eventuais distinções nas próximas aulas para outros padrões, inclusive estrela da manhã, e para o caso em que a vela anterior difere da direção de chegada.

## Aula 1 · Leitura barra a barra e preenchimento da região

Arquivo `7 - Candles/1.mp4` · 12min14s · EUR/USD em M1 e desenhos esquemáticos. Tempos aproximados.

| Tempo | Leitura do professor |
|---|---|
| 00:00–01:59 | Parte do gráfico e passa a desenhos sem cor direcional. Agrupa as velas com corpo dominante e pouca devolução, inclusive as que deixam pequenos pavios, como candles de tendência. A cor indica o sentido. |
| 02:00–03:32 | Desenha três velas saindo do suporte. Chama de **gap de medida** a distância entre o fechamento da primeira e a abertura da terceira. Interpreta o espaço como força da impulsão em direção ao topo. Espelha o exemplo para uma queda a partir da resistência. |
| 03:33–04:53 | Agrupa corpos pequenos com sombras amplas, inclusive corpos em uma extremidade, como dojis ou candles de lateralização. A leitura vale para o intervalo de uma barra. Uma única vela assim pode aparecer durante uma tendência de alta ou de baixa. |
| 05:00–05:35 | No topo do desenho, as velas de alta diminuem perto da resistência. Várias barras curtas podem ocupar a faixa antes da reação. Por volta de 05:25, ele menciona usar pavios ou corpos conforme a referência observada. |
| 05:36–06:55 | No fundo do mesmo canal, a queda deixa uma sombra inferior. Considera tanto consolidação quanto reversão. Mostra o preço voltando a explorar o espaço do pavio até o extremo da zona. A explicação se refere a uma lateralização em canal amplo. |
| 07:10–08:40 | Relaciona gráfico, regiões, direção e força da tendência com a leitura da barra na chegada. O surgimento de lateralidade chama atenção para possível perda de força. |
| 08:40–10:20 | No EUR/USD, separa pequenos blocos de consolidação. Em 09:30–09:55, uma barra vermelha acima do tamanho normal percorre quase todo o canal, do topo ao fundo. Depois destaca o preenchimento de uma barra anterior e a possibilidade de continuidade. |
| 10:20–11:32 | Amplia o gráfico, marca disputas e cita a divisão do canal em 50% ou 100%. Mostra uma tentativa que falha e outra em que o preço volta a preencher o espaço junto ao topo. Os percentuais descrevem posições no canal. |
| 11:32–12:14 | Questiona a precisão da linha e a simetria da marcação. Recomenda observar a reação após o preço explorar a região. O candle funciona como chave depois de identificar o gráfico, o nível e a forma de chegada. |

**Três distinções para revisar nos prints.** O gap de medida compara a primeira e a terceira velas, com a segunda entre elas. Pode existir mesmo com aberturas consecutivas iguais aos fechamentos anteriores. O preenchimento descreve quanto do espaço da faixa ou do pavio o preço voltou a percorrer. A aula deixa em aberto se basta a máxima ou mínima tocar o extremo ou se o corpo precisa fechar ali. Já a lateralização de uma barra descreve a disputa naquele minuto. O rótulo LATERAL do painel avalia a estrutura de várias velas.

## Aula 1.1 · Abertura, fechamento e padrões de reversão

Arquivo `7 - Candles/1.1.mp4` · 12min38s · Esquemas de alta, baixa e canal horizontal.

| Tempo | Leitura do professor |
|---|---|
| 00:00–02:29 | Retoma o desenho do PDF de uma página. Abertura e fechamento delimitam o corpo. As sombras registram os extremos além dele. Quando a compra cede e começa uma vela de baixa, descreve uma pequena reversão de fluxo. |
| 02:30–04:00 | Desenha uma subida até a resistência. O preço toca a faixa, fecha abaixo e deixa pavio superior. Procura perda de força e alinhamento com um topo ou fundo anterior. O histórico que justificaria esse alinhamento é mencionado como hipótese no desenho. |
| 04:00–04:53 | Em suporte após queda, interpreta o harami como indecisão. Considera o engolfo mais claro porque a reação compradora envolve o movimento anterior. A explicação deixa em aberto o tratamento dos pavios na contenção do harami. |
| 04:53–05:38 | Na linha de perfuração, descreve recuperação superior a 50% da vela anterior. Na estrela da manhã distingue queda, indecisão ou oposição e retomada compradora. Menciona a superação da máxima durante essa retomada. |
| 05:39–06:25 | Distingue três caminhos na região. O preço pode tocar e reagir, oscilar na faixa ou atravessá-la e retornar para dar continuidade. A estrela da manhã exemplifica a mudança de domínio entre vendedores e compradores. |
| 06:26–07:20 | Os três soldados ilustram a força da mudança. No martelo, destaca a extensão do pavio inferior como indício da recuperação compradora. No doji, separa a indecisão da posterior superação da máxima. |
| 07:21–08:44 | Destaca três padrões de alta, circulados juntos em 07:54. Condiciona sua interpretação à força da região e à ausência de movimento ligado a notícia. |
| 08:45–10:08 | Destaca três padrões de baixa junto à resistência. Em 09:09–09:13 corrige verbalmente a cor do enforcado verde no desenho para vermelho. Em 09:50 volta a usar os termos martelo invertido e enforcado próximos um do outro. Priorizar a figura, a posição do pavio e o contexto ao comparar exemplos. |
| 10:28–11:15 | Mostra a oscilação entre duas faixas horizontais. Identifica uma possível perfuração e comenta que também poderia aparecer um martelo naquela região. |
| 11:16–12:38 | Atribui a reação à região já relevante no histórico. O padrão mostra como o preço reagiu ali. Retoma a possibilidade de rompimento, retorno e continuidade e indica o material de 16 padrões. |

### Seis padrões destacados pelo professor

| Na chegada ao suporte após queda | Na chegada à resistência após alta |
|---|---|
| Engolfo de alta, com o segundo corpo cobrindo o primeiro | Engolfo de baixa, com reação vendedora envolvendo o primeiro corpo |
| Estrela da manhã, com pausa entre a queda e a recuperação | Estrela cadente, com sombra superior longa e corpo perto da mínima |
| Martelo, com recuperação a partir da mínima e sombra inferior longa | Enforcado, com sombra inferior longa após a subida |

**Leitura das figuras.** Em 07:54 e 09:13 aparecem velas anteriores e posteriores ao candle central. A estrela da manhã usa três velas na própria definição. O desenho do martelo inclui uma vela verde posterior, e o do enforcado inclui uma vermelha posterior. Falta esclarecer em exemplos ao vivo quando o professor decide pela entrada. Para uma reprodução, congelar no fechamento do candle central antes de revelar a vela seguinte.

**Percentuais citados.** Em 07:21–08:44 e 09:13–09:50, o professor menciona 60% a 80% e alterna referências a reversão, ocorrência e ganho. Faltam a amostra, o horizonte, a definição do evento e o método de contagem. Os percentuais ficam registrados como estimativas pessoais do professor.

### Relações com o curso e o projeto

- **Fluxo de chegada.** Comparar a barra que percorreu o canal em 09:30 da aula 1 com o disparo final da [aula 1.3 do módulo 6](03-movimento-dos-precos.md). Anotar a distância disponível antes da vela, quanto ela percorreu e como fechou na região. O tamanho isolado permite mais de uma leitura.
- **RRC.** A aula 1.1 descreve o retorno após a passagem pelo nível. A aula 1.2 do módulo 6 detalha o afastamento e as oscilações anteriores ao retorno. O projeto adotou essa leitura mais exigente.
- **Corpos e pavios.** O usuário definiu bordas dos corpos para formar horizontais no M1. O professor observa também a exploração da sombra na chegada. É possível descrever onde a região foi formada e até onde o preço a testou como duas observações distintas.
- **Correspondência com a simulação.** O martelo destacado para alta tem sombra inferior. O candidato CALL atual usa sombra superior e corpo vermelho no suporte. O enforcado de baixa do slide tem a geometria do candidato PUT atual, mas a correção verbal sobre a cor merece confronto com exemplos reais. São pontos para a revisão após os envios. Preservar a tendência terciária M1 e o veto a sinais contra ela.

## Aula 1.2 · Liquidez, volatilidade e horários

Arquivo `7 - Candles/1.2.mp4` · 14min43s. Tempos aproximados.

| Tempo | Explicação do professor |
|---|---|
| 00:00–01:30 | Relaciona liquidez ao volume negociado. Usa corpos direcionais para ilustrar pressão compradora chegando à resistência e vendedora chegando ao suporte. |
| 01:30–02:59 | Na queda até o suporte, interpreta o surgimento de sombras inferiores como possível perda de pressão vendedora. Na alta até a resistência, examina a perda de pressão compradora. |
| 03:00–04:13 | Define volatilidade pela intensidade das variações em um intervalo. Chama atenção para idas e voltas rápidas durante a formação da vela junto ao nível. |
| 04:14–05:45 | Pavios concentrados em um extremo podem sugerir defesa. Muitos pavios espalhados dificultam a leitura do fechamento. Mesmo que haja reação, o preço ainda pode explorar a faixa. Retoma o preenchimento da aula 1 e a possibilidade de ficar de fora. |
| 05:55–06:25 | Mostra o espaço entre velas consecutivas como exemplo de descontinuidade. Na aula 1, o gap de medida comparava a primeira e a terceira velas. |
| 06:26–09:20 | Compara AUD/JPY, EUR/JPY, AUD/USD, CAD/JPY e USD/JPY com EUR/USD e USD/CAD. Cita muitos pavios no EUR/USD como motivo para verificar o contexto, inclusive notícias e eventos. |
| 09:21–13:05 | Relaciona pares às sessões de Sydney, Tóquio, Londres e Nova York. Em 10:30–10:43 relata preferência pessoal por 6h–12h. Os horários e a classificação dos pares pertencem ao exemplo da gravação. |
| 13:06–14:30 | Corrige a referência anterior a CAD. Identifica CAD como dólar canadense e passa a citar NZD/JPY no exemplo noturno. |

**Limite da observação.** O print permite medir corpos, sombras e distribuição dos contatos. A velocidade das oscilações exige observar a formação da vela. As inferências do professor sobre volume e quantidade de participantes vão além do que a imagem de uma vela fechada permite medir.

## Aula 1.3 · Candle de força, impulsão e exaustão

Arquivo `7 - Candles/1.3.mp4` · 09min36s. A explicação termina por volta de 08:04.

| Tempo | Explicação e exemplos |
|---|---|
| 00:30–01:00 | O professor define o candle de força pela ausência de pavio do lado da abertura. Na alta, abertura na mínima. Na baixa, abertura na máxima. O desenho admite sombra na outra extremidade. |
| 01:10–02:35 | No EUR/USD, mostra força compradora saindo de suporte anterior e força vendedora saindo de resistência. Volta a um exemplo de venda já no suporte para destacar a posição na estrutura. |
| 02:40–03:30 | Dá atenção à quebra de suportes e resistências anteriores. Mostra também uma alta que chega a uma antiga área de suporte agora atuando como resistência. O preço recua ali apesar da força compradora. |
| 03:35–04:35 | No desenho de alta, a vela que parte do fundo em direção à resistência representa impulsão. A última expansão ao alcançar a resistência pode representar exaustão. |
| 04:40–05:32 | Espelha a leitura na queda. Em 05:00–05:20, a venda acelera novamente ao atingir o suporte e o professor interpreta esse impulso final como exaustão. |
| 05:40–06:39 | Compara velas que param em níveis anteriores com uma vela que rompe uma lateralização e inicia o deslocamento. |
| 06:40–08:04 | Marca no gráfico os exemplos de impulsão e exaustão. Em 07:10–07:20 retoma a chegada ao suporte. Usa a posição da vela na estrutura como filtro para interpretar o gatilho. |

**Cor do sinal.** O trecho de 05:00–05:20 se aproxima do exemplo do usuário. O professor explica a exaustão da venda no suporte. Continua pendente uma comparação explícita entre a cor do sinal e a da vela anterior, inclusive se a vela de exaustão seria o próprio gatilho.

**Relação com o módulo 6.** A aula 1.3 do módulo 6 descreve a sequência de chegada. A aula 1.3 do módulo 7 acrescenta a posição da abertura dentro da vela e a localização da vela no percurso. Para revisar exemplos, marcar o nível que já existia, de onde a perna saiu e quanto espaço restava ao fechar a vela, antes de revelar a próxima.

## Aula 2 · Candles de reversão e níveis anteriores

Arquivo `7 - Candles/2.mp4` · 29min37s. A explicação termina perto de 23:57. Tempos aproximados.

### Martelo no suporte · EUR/CAD

| Tempo | O que o professor mostra |
|---|---|
| 03:05–03:30 | Ao rever uma entrada perdida, reconhece que confundiu a vela com um martelo. Exige cauda de pelo menos duas vezes o corpo. |
| 04:23–05:05 | O martelo vermelho acompanha a cor da queda. O pavio revela reação compradora, mas ele considera possível outra vela de venda levar o corpo ao suporte antes da reversão. Usa a metáfora da barra Pinóquio para esse risco de antecipação. |
| 05:15–05:55 | Contrasta o fechamento verde. Interpreta que os compradores recuperaram a queda dentro da própria vela e fecharam acima da abertura. Ressalva que a leitura da cor é uma preferência pessoal. |
| 06:00–06:10 | Em 06:05, o pavio vermelho alcança a linha azul e o corpo permanece acima. Ele diz que aguarda o preenchimento. |
| 06:11–06:33 | A queda perde força. Em 06:27, o corpo do martelo verde está na faixa azul, com sombra inferior atravessando o suporte. Ele relata que consideraria a compra nesse cenário. |

**Leitura para o projeto.** Os desenhos mudam tanto a cor quanto a posição do corpo em relação ao suporte. Para isolar o efeito da cor seria preciso comparar chegadas e posições equivalentes. A aula trata da cor da queda. O caso de uma vela anterior verde dentro de uma perna de baixa continua aberto. O exemplo também difere do candidato CALL atual, que procura sombra superior no suporte. A cor, sozinha, não resolve essa diferença de geometria.

### Outros exemplos e ressalvas

| Tempo | Observação |
|---|---|
| 06:40–07:35 | Doji representa disputa com pouco deslocamento líquido. O professor dá peso à indecisão em um topo ou fundo. |
| 07:38–09:37 | No engolfo de alta em suporte, observa se algum topo ou fundo anterior limita a subida. Mostra também engolfos de baixa, comenta durações diferentes e utiliza diagonais curtas para ler a continuação. |
| 09:38–10:53 | Distingue harami e engolfo. Desenha uma vela menor após expansão de exaustão e descreve possível preenchimento da vela maior. Menciona 30% e 50% no desenho. A inclusão dos pavios na definição permanece aberta. |
| 10:55–13:30 | Mostra martelo seguido de pião em fundo e, em outro trecho, piões, doji e engolfo de baixa. Uma tentativa de alta perde força na metade do canal. Distinguir o topo local do limite superior do canal inteiro. |
| 13:34–14:55 | Marca extremos de dojis e piões antigos, projeta três referências e avança o gráfico para observar reações e rompimentos. Para reproduzir, fixar os níveis antes de revelar as velas seguintes. |
| 15:00–17:17 | No NZD/USD, usa martelo, pião e engolfo como referências. Por volta de 16:00 cogita alta após doji. Em 16:50–17:00 reconhece a perda do fundo. Registrar a expectativa e o resultado separadamente. |
| 17:20–18:18 | Observa a passagem de canal estreito para lateralização mais ampla. Menciona Bear 180 e Bull 180 como outra leitura que prefere em tendência. |
| 18:25–20:30 | Entra após identificar engolfo e só depois percebe um doji antigo no caminho. Relata perda e revê a decisão no meio da faixa. Distingue a tentativa de continuidade de uma nova operação no retorno à diagonal curta. |
| 20:50–23:57 | Mostra nova disputa em níveis próximos, reconhece dificuldades e perdas durante a demonstração. Encerra destacando a importância do contexto. O saldo relatado agrega tentativas de valores diferentes. |

**Relações com as referências.** O professor usa “inside bars” de forma ampla ao recapitular vários padrões. A Bíblia dos Candles, pp. 137–138, descreve a barra interna por contenção. O exemplo do engolfo em 18:25 retoma a questão do espaço disponível após o sinal. Para a revisão, verificar se o obstáculo já era visível antes da entrada. As referências históricas de pavios da demonstração ficam separadas do critério por corpos escolhido para o painel.

## Referências em PDF

As páginas abaixo seguem a numeração dos arquivos PDF. Os dois primeiros materiais são do Treinamento Hunter. A Bíblia dos Candles é uma referência complementar. Os nomes e os critérios que o professor demonstrar nas próximas aulas poderão ser comparados com estes exemplos.

## A vela e o movimento que a antecede

**O que são candels.pdf, p. 1.** O desenho de Cadu Rinaldi mostra as quatro referências de uma vela. Na alta, a abertura fica na base do corpo e o fechamento no topo. Na baixa, a ordem se inverte. Os extremos das sombras indicam máxima e mínima do período. A distância entre abertura e fechamento mostra o deslocamento líquido. O próprio material ressalta que os padrões expressam possibilidades.

**Limite da leitura.** Uma vela com sombra superior longa mostra que o preço chegou acima do corpo e terminou abaixo da máxima. Para saber se houve várias tentativas no mesmo nível ou um único disparo perto do fechamento, é preciso observar o percurso. Essa distinção importa na leitura de exaustão da [aula 1.3](03-movimento-dos-precos.md).

**Exemplo no M1.** Dentro de uma tendência de alta, três velas de queda podem representar uma correção até um suporte já marcado. Uma vela de corpo curto e pavio inferior longo ali se parece com o martelo da p. 5. A mesma forma depois de uma subida até a resistência se parece com o enforcado da p. 17. Convém registrar separadamente a direção M1, a última perna e o nível alcançado.

## Os 16 padrões do guia Hunter

Fonte: *Os padrões de velas são usados.pdf*, 36 páginas. As pp. 2–3 apresentam o gráfico diário e a anatomia da vela. Cada explicação abaixo ocupa uma página seguida de uma figura. A p. 36 recomenda interpretar o padrão em conjunto com a análise do gráfico.

| Páginas | Padrão | O detalhe a conferir no desenho |
|---|---|---|
| 4–5 | Martelo | Após queda, corpo pequeno na parte alta e sombra inferior longa. O texto admite as duas cores e atribui mais força ao verde. |
| 6–7 | Martelo invertido | Após queda, corpo na parte baixa, sombra superior longa e pouca sombra inferior. O preço chegou a subir e devolveu parte do avanço. |
| 8–9 | Engolfo de alta | O corpo verde cobre o corpo vermelho anterior. Comparar aberturas e fechamentos. |
| 10–11 | Linha de perfuração | Após vela vermelha longa, a verde recupera pelo menos metade do corpo anterior. A figura marca o meio do corpo. |
| 12–13 | Estrela da manhã | Queda forte, corpo pequeno e reação compradora na terceira vela. A versão tradicional admite separação entre os corpos. |
| 14–15 | Três soldados brancos | Três corpos de alta avançam com fechamentos progressivos e sombras pequenas após uma queda. |
| 16–17 | Homem pendurado ou enforcado | Geometria do martelo após alta. A sombra inferior revela pressão vendedora durante o período, apesar da recuperação. |
| 18–19 | Estrela cadente | Geometria do martelo invertido após alta. O preço devolve o avanço junto ao topo. |
| 20–21 | Engolfo de baixa | O corpo vermelho cobre o verde anterior após alta. Há uma inconsistência no texto da p. 20, detalhada abaixo. |
| 22–23 | Estrela da tarde ou da noite | Alta forte, corpo pequeno e reação vendedora. Observar quanto do primeiro avanço o terceiro corpo devolve. |
| 24–25 | Três corvos pretos | Três corpos de baixa com fechamentos descendentes e sombras curtas depois de uma alta. |
| 26–27 | Cobertura de nuvem escura | A segunda vela abre acima do corpo verde e fecha abaixo do meio dele. A figura inclui uma vela posterior marcada como confirmação. |
| 28–29 | Doji | Abertura e fechamento próximos ou iguais. O guia o agrupa com continuações e descreve a vela isolada como neutra. |
| 30–31 | Pião | Corpo pequeno central entre sombras de tamanho semelhante. Sugere disputa ou pausa. |
| 32–33 | Três métodos de baixa | Vela vermelha longa, três pequenas de alta contidas no movimento inicial e nova expansão de baixa. |
| 34–35 | Três métodos de alta | Vela verde longa, três pequenas de baixa e nova expansão de alta. A quinta vela completa a sequência. |

**Comparações para rever nas aulas.** A perfuração e a nuvem escura usam o ponto médio do corpo. O engolfo exige cobertura integral do corpo. A p. 20 descreve uma segunda vela longa e depois associa maior relevância a uma segunda vela menor. A figura da p. 21 e a Bíblia, p. 111, apoiam a leitura de cobertura integral. Fica em aberto como o curso trata igualdade nas bordas, pavios e diferenças de abertura entre sessões no M1.

## Bíblia dos Candles · mapa de leitura

| Páginas | Conteúdo e exemplos relevantes |
|---|---|
| 1–15 | Apresentação, história e anatomia. Comparar corpo, amplitude total e sombras para descrever a vela antes de atribuir direção ao padrão. |
| 16–27 | Engolfos e dojis. Na libélula, abertura e fechamento ficam perto da máxima, com sombra inferior dominante. Na lápide ficam perto da mínima, com sombra superior dominante. Observar qual extremo da estrutura está sendo testado. |
| 28–39 | Estrelas de três velas, martelo e estrela cadente. A p. 37 cita sombra superior de duas vezes o corpo para a estrela cadente. Essa proporção vale como referência específica daquele trecho. |
| 40–50 | Harami, pinças e exercícios. As pinças destacam duas tentativas em máximas ou mínimas próximas. Na p. 49, o martelo também participa de uma formação de duas velas. Isso ilustra por que duas etiquetas podem descrever parte da mesma evidência. |
| 51–69 | Estrutura em tendência, impulso e correção, suportes e resistências, diagonais e lateralização. A p. 68 mostra um trecho irregular de limites difíceis de marcar. A p. 61 usa dois pontos para traçar uma diagonal. O projeto pede três contatos para confirmá-la. |
| 70–78 | Análise em várias escalas, com preferência do livro por períodos maiores. O usuário escolheu a tendência terciária em M1 e descartou acrescentar zonas H4. |
| 79–108 | Pin bars, contexto, entradas e confluência. Na p. 98, uma alta retorna à antiga resistência, agora tratada como suporte. O desenho reúne rejeição, média e retração na mesma área. O livro também exemplifica reações nas bordas de uma lateralização. |
| 109–132 | Engolfo em tendência, em faixa e junto a referências técnicas. A p. 111 compara corpos de cores opostas. A p. 116 mostra a quebra de uma resistência, afastamento e retorno ao nível com engolfo. A p. 119 ilustra uma queda com médias. As pp. 125–132 discutem lateralização, falsas saídas e oferta e demanda. |
| 133–136 e 162–166 | Gestão de risco, tamanho de posição, alvos e stops em operações com saída por preço. As relações de risco e retorno desses exemplos dependem dessa forma de saída. |
| 137–157 | Barra interna, consolidação e falso rompimento. As pp. 149–150 desenham saídas frustradas nos dois sentidos. Na p. 156 o preço supera a resistência, retorna e cai. Distinguir a primeira passagem, a volta para dentro da faixa e o movimento posterior. |
| 158–161 e 167–168 | Exemplos combinados, revisão e prática. Para estudar uma figura resolvida, cobrir as velas posteriores e reconstituir o que era identificável naquele instante. |

### Harami e barra interna

A p. 40 contém uma frase que exige fechamento fora da vela anterior. O desenho na mesma página e a explicação da p. 41 mostram o corpo menor contido no maior. As pp. 137–138 descrevem contenção da barra inteira. Para acompanhar o curso, registrar duas verificações independentes.

1. **Corpos.** As duas bordas do segundo corpo cabem entre a abertura e o fechamento do primeiro?
2. **Amplitude.** A máxima e a mínima da segunda vela cabem entre a máxima e a mínima da primeira?

Uma segunda vela com o corpo dentro e a sombra acima da primeira satisfaz apenas a primeira condição. Esse caso ajuda a esclarecer o harami de baixa comentado depois da entrada no [exemplo de 04:51 a 05:35](01-estrutura-e-ciclo.md).

## Relações com o app e questões para o curso

- **Nome e contexto.** Na simulação atual, o candidato CALL usa corpo vermelho com sombra superior longa junto ao suporte. O candidato PUT usa corpo verde com sombra inferior longa junto à resistência. O código chama o segundo formato de martelo verde. No guia Hunter, após uma perna de alta, essa forma recebe o nome de enforcado. Conferir se o professor nomeia pela forma, pela perna imediatamente anterior ou pela tendência M1.
- **Região e sinal.** O usuário admite o candle-chave como reforço da região. Para avaliar um sinal, localizar a faixa que já existia antes dele. O veto a sinais contra a tendência M1 continua sendo uma decisão do projeto.
- **RRC e falso rompimento.** Comparar a p. 116 com a p. 156 e com a [aula 1.2](03-movimento-dos-precos.md). Marcar de que lado o preço fechou, quanto se afastou, se oscilou fora e por qual lado retornou. Uma quebra da vela mãe e uma quebra da região podem ocorrer em momentos distintos.
- **Fluxo.** Os três soldados e os três corvos descrevem sequências de avanço. A aula 1.3 também considera a distância percorrida até a região e o tamanho do último corpo em relação aos anteriores. Uma sequência curta, uma progressão sustentada e um disparo isolado merecem registros distintos.
- **Confirmação.** Na próxima demonstração, anotar qual vela completa o padrão, se o professor aguarda outro fechamento e quando a região já era conhecida. A vela usada para confirmar só pode participar da leitura após fechar. Registrar o resultado da simulação em separado.
