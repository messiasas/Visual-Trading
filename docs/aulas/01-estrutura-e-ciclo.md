# Visual Trading | Estrutura e ciclo do movimento

[Desafios em avaliação e critérios para decidir cada ajuste](desafios.md)

Módulo 4 em estudo. Aulas recebidas até aqui — 1, 1.1, 1.1.2, 1.2, 2, 3 e 4. Referência para a Fase 05. A revisão completa aguarda o restante do módulo. Os tempos são locais a cada gravação. As interpretações do professor descrevem uma metodologia a testar em simulação.

## Metodologia do usuário para avaliar uma entrada

Sequência relatada pelo usuário para orientar a revisão do Visual Trading. As perguntas abaixo são critérios pessoais. As regras do aplicativo continuam experimentais e a revisão integral das aulas segue pendente.

| Ordem | Pergunta do usuário | O que conferir no aplicativo |
|---|---|---|
| 1. Gráfico | O gráfico como um todo está claro, com suportes e resistências visíveis, candles de tamanho regular e pouco pavio? | Verificar como a altura relativa e as proporções dos pavios são usadas no conjunto das velas. Separar irregularidade real de falhas do detector. |
| 2. Tendência | Há uma tendência clara ou o preço está lateralizado, em disputa entre regiões? | Comparar a leitura dos topos e fundos M1 com exemplos direcionais, laterais e inconclusivos. |
| 3. Regiões | Que níveis o preço respeita? Após um rompimento, há espaço para um possível pullback? | Examinar os toques e as reações de cada faixa, o rompimento e o eventual retorno. Distinguir um retorno possível de um já observado. |
| 4. Sinal | Apareceu um padrão de candle na região marcada que sugere respeito ao nível? A próxima vela seguiu a direção esperada? | Identificar primeiro o padrão e a região já conhecida. Usar a próxima vela apenas para avaliar o resultado em simulação. Nenhum padrão garante o movimento. |

### Tópico 1 · Gráfico na prévia

**Classificador revisado após autorização do usuário.** [Comparação das duas versões nos 31 prints](comparacao-31-prints.md). As regras numéricas abaixo são experimentais. A recuperação de 10 e 20 velas continua valendo.

Nas 30 fechadas, procurar dois extremos locais do mesmo lado separados por pelo menos três colunas. Usar apenas extremos com duas velas já fechadas de cada lado. Medir distância e afastamento em alturas medianas. Exigir distância de até 0,5, reação mínima de 0,75 em ambos os testes e nenhum fechamento mais de 0,15 além da faixa entre eles. A reação usa o fechamento do teste e os dois seguintes já observados. Com distância até 0,35 e reação de 1 ou 1,5, elevar a qualidade da região para 2 ou 3. O melhor par pesa em dobro. É uma avaliação visual preliminar, sem mudar a seleção de zonas, a tendência ou os padrões de entrada.

Altura total e corpo são comparados separadamente às respectivas medianas. A exigência sobre pavios pode cair de 18 para 12 corpos predominantes com uma região forte. A variação das somas de cinco corpos consecutivos penaliza trechos irregulares. Com 85 testes passando, falta avaliar a generalização em novos exemplos e o comportamento ao vivo.

**Interpretação confirmada após a terceira série.** Em RUIM é difícil identificar onde o preço pode reagir. Em MÉDIO o gráfico é compreensível, mas exige mais seletividade nas regiões. Em BOM as regiões são claras e respeitadas, mesmo com algumas irregularidades. Nos prints 4 e 8 da série MÉDIO, o usuário apontou o excesso de pavios como possibilidade.

MÉDIO também descreve uma mudança gradual. Um gráfico BOM pode começar a apresentar regiões um pouco confusas. Um RUIM pode voltar a mostrar níveis legíveis antes de exibir reações consistentes.

O usuário definiu mínimo de 30 candles e queda direta para RUIM em mudanças bruscas porque a nova estrutura ainda é incerta. A implementação inicial mantém 30 velas M1 fechadas. Como hipótese do assistente, uma última vela com altura total incluindo pavios ≥ 4 vezes a mediana das 29 anteriores prevalece sobre a pontuação. O fator 4 continua experimental.

**Recuperação aprovada pelo usuário.** Antes, a nota podia voltar a BOM no fechamento seguinte. Agora a vela extrema conta como zero. Até 9 fechamentos posteriores mantém RUIM. Do 10º ao 19º a nota máxima é MÉDIO. A partir do 20º vale a nota obtida nas 30 últimas velas. Um novo evento reinicia o prazo. Em cada quadro o script busca o evento mais recente nas últimas 20 fechadas, usando a mediana das até 29 anteriores visíveis a cada candidata (mínimo de 10 com 30 visíveis). Lacunas e mudanças do recorte podem afetar a reconstrução. 81 testes passaram, incluindo limites, repetição de quadro, novo evento e qualidade insuficiente. Falta validar em gravação e ao vivo.

**Terceira série do usuário · nove exemplos MÉDIO.** A nota é do usuário. Hipóteses visuais do assistente a conferir nos prints 1, 3, 5 e 6 incluem reações identificáveis com pavios e corpos irregulares. Nos prints 2, 4, 8 e 9 há trechos direcionais intercalados com pausas e sobreposições. No 7, vários topos próximos à esquerda antecedem um rompimento e o retorno atravessa a faixa. Comparar com o 7 BOM da segunda série e perguntar o que pesa na nota. Nenhuma regra nova foi validada.

**Segunda série do usuário.** BOM nos prints 1, 2, 4, 5, 6, 7, 8 e 9. RUIM no 3. As justificativas a seguir são hipóteses visuais do assistente. Os prints 4 e 5 parecem mostrar parte do mesmo movimento em escalas diferentes. No 7 há dois topos próximos em altura com recuos visíveis. No 3 também há topos próximos, mas há fortes devoluções entre eles e bastante sobreposição no centro. Nos exemplos 6 e 8 há pavios longos e corpos variados apesar da nota BOM. O usuário confirmou que aceita maior irregularidade nos corpos e pavios quando os suportes e resistências são claros e respeitados. Um candle de sinal durante a formação da região reforça essa avaliação. Não há limites numéricos definidos.

**Exemplos do usuário · primeira série de 13 gráficos RUIM.** Nos exemplos 2, 4 e 7, a tendência visível não compensou a irregularidade no tamanho das velas, a frequência de pavios, a dificuldade de localizar suportes e resistências, a falta de candles-chave nessas regiões e o pouco respeito aos níveis. Esses motivos foram explicitados para os três exemplos. Nos demais, a classificação está confirmada e as justificativas individuais permanecem abertas.

A avaliação geral do usuário já considera a clareza das regiões e como o preço reage nelas. A classificação experimental verifica apenas a existência de uma faixa candidata nesse quesito. O usuário definiu candle-chave como um padrão que sinaliza uma possível entrada, por exemplo o martelo. O usuário inicialmente dispensou esse critério na classificação. Depois esclareceu seu papel como reforço opcional na formação da região. A avaliação do sinal para uma entrada específica fica no tópico 4. O classificador permanece inalterado.

O usuário pediu a classificação à direita das marcações. Pelo exemplo dele, BOM (verde) e MÉDIO (amarelo) liberam a tendência. RUIM (vermelho) e a ausência de dados (—) bloqueiam a análise posterior. A captura continua para detectar mudanças. Regras de passagem dos demais tópicos ficam para suas respectivas revisões.

Hipótese experimental do assistente, pendente dos prints do usuário. Nas últimas 30 velas fechadas visíveis, contar um ponto por condição atendida.

- Pelo menos 21 alturas totais entre 50% e 150% da mediana.
- Pelo menos 18 corpos ocupando 60% ou mais da altura total.
- Ao menos uma faixa candidata com toques repetidos, antes da seleção por tendência.

Três pontos dão BOM, dois MÉDIO e zero ou um RUIM. A largura de zoom não entra na nota. A reprodução de quadros em 00:15, 01:45, 04:00 e 06:05 da gravação 215755 resultou em quatro RUIM. Isso não valida os limites. Comparar com os exemplos comentados antes de ajustar e aguardar validação em cada tópico.

## Primeira aplicação autorizada durante o módulo

O filtro M1 já restringe as simulações aos martelos em região favorável e na direção dos dois últimos topos e fundos alternados. Os demais ajustes aguardam a revisão do módulo. Parâmetros experimentais do aplicativo: 30 velas fechadas recentes, último pivô com até 10 velas posteriores e diferença superior a 10% da altura mediana das últimas 20 velas (mínimo de 1 pixel). Um fechamento além do último fundo na alta ou topo na baixa suspende a direção. Não há classificação automática de Wyckoff nem leitura M15 nesta etapa.

## Atualização posterior · seleção de regiões

**Exemplo posterior do usuário · dois níveis horizontais.** No recorte com máxima 0,053155 o usuário mantém a linha superior, testada por baixo como resistência, e descarta a inferior quando vários corpos passam a atravessá-la em ambos os sentidos. Uma região pode perder validade depois de marcada. Avaliar somente as velas disponíveis em cada instante. Distinguir cruzamentos de corpos de pavios que testam o nível e retornam. Não foi definido um limite numérico para cruzamentos alternados.

O filtro de zonas passou a usar uma referência visual M15 opcional. Usa o relógio local e a posição das 15 velas M1 do quarto anterior na mesma captura. Dispensa o bônus quando faltam colunas. Não reconstrói preços absolutos. O rótulo M15 sinaliza coincidência com um extremo daquele bloco.

São exibidas até três regiões, no máximo duas por lado. A seleção compara toques espaçados, pivôs, direção M1, distância e deslocamento dos fechamentos até quatro velas após cada visita. Saídas fortes de faixas são uma aproximação visual da aula 4. Não há identificação de participantes ou confirmação de uma fase de Wyckoff.

Um fechamento além da margem suspende a região. Dois consecutivos confirmam rompimento. Para inverter a função, a faixa precisa de 11 velas posteriores e três novos toques espaçados. São parâmetros experimentais. As simulações avaliam as zonas anteriores ao candle de sinal.

## Aula 1 · Suporte e resistência como técnica e suas variáveis

| Tempo em 1.mp4 | Leitura da aula |
|---|---|
| 00:40–01:50 | O professor organiza o gráfico em ondas alternadas. Topos e fundos anteriores fornecem referências de resistência e suporte para interpretar o movimento seguinte. |
| 05:20–06:50 | O desenho distingue níveis horizontais e canais inclinados. A fala menciona cerca de 45° e mostra um rompimento com possível retorno. O retorno nesse momento é uma hipótese. |
| 07:00–09:55 e 12:30–12:50 | Médias, bandas de Bollinger e Fibonacci são exemplos de ferramentas auxiliares. A leitura também é apresentada com gráfico limpo. |
| 10:50–12:10 | No exemplo de 11:36, há indecisão seguida de expansão até a resistência marcada em amarelo. A sombra alcança a região de topos anteriores. O professor interpreta a queda subsequente como evidência de exaustão. |
| 12:50–13:30 | Distingue retração, reversão de uma fase e rompimento seguido de retorno e continuidade. |

## Aula 1.1 · As 3 fases do ciclo do mercado

| Tempo em 1.1.mp4 | Leitura da aula |
|---|---|
| 00:30–01:40 | A sequência de movimentos e correções forma topos e fundos crescentes. O professor chama suporte e resistência de locais de decisão e consolidação de indecisão. |
| 02:05–02:40 | Candle de força é descrito pela ausência de pavio na abertura. Para alta, o pavio observado é o inferior. Para baixa, o superior. A aula não define tolerância em pixels. |
| 03:05–03:55 | Enquanto a faixa se mantém, suas bordas são as referências. Ao explicar RRC, o professor corrige a expressão para rompimento, retração e continuidade. |
| 04:00–06:15 | Saída de consolidação e comparação de extremos sucessivos. A direção depende da evolução conjunta dos topos e fundos. |
| 06:20–07:20 | Em 06:36, a marcação ilustra saída por baixo da faixa, retorno e nova queda. Depois, uma reação de alta parte do suporte e chega à região de resistência anterior. O professor destaca o risco de interpretar essa chegada como início de alta. |
| 07:30–08:45 | Em alta, destaca fundos. Em baixa, destaca topos. Na lateralização, acompanha as duas bordas. |

## Aula 1.1.2 · As fases na tendência terciária

| Tempo em 1.1.2.mp4 | Leitura da aula |
|---|---|
| 00:08–00:55 | O professor distingue tendências primária, secundária e terciária. No esquema de alta e queda, nomeia acumulação, excesso, distribuição e pânico. |
| 01:20–02:18 | Na queda, identifica distribuição, participação e nova distribuição. Traça as bordas e aponta um retorno ao nível rompido, associado ao RRC. As dez oportunidades contadas em retrospecto não são dez resultados verificados. |
| 02:27–03:10 | Ao ampliar um trecho lateral da visão geral, identifica faixas menores conectadas por deslocamentos. Um trecho pode ser lateral na escala maior e apresentar movimentos direcionais na menor. |
| 03:11–03:44 | Para a metodologia de opções binárias, o professor procura a sequência de fases na tendência pequena. Se não consegue reconhecer um ciclo, orienta ficar de fora. |

## Aula 1.2 · Quando não operar

| Tempo em 1.2.mp4 | Leitura da aula |
|---|---|
| 00:09–00:58 | Após uma queda, a acumulação se prolonga. O retângulo amarelo contém oscilações, mas o professor não identifica a passagem para um novo movimento direcional e outra faixa. Chama esse trecho de range sem ciclo. |
| 01:00–01:25 | Na alta, usa acumulação → participação pública → excesso. Na baixa, distribuição → participação pública → pânico. Também resume a dinâmica recorrente como acumulação → tendência → acumulação. |
| 01:26–02:30 | Menciona uma possível técnica futura para lateralizações. Nesta aula, recomenda evitar o trecho sem ciclo e mostra um segundo exemplo. Não fornece critérios para liberar a exceção. |
| 02:31–03:08 | Aponta uma sequência de sombras e dojis. Reconhece que há vários suportes e resistências ali e ainda assim descarta o trecho por falta de ciclo. Um único doji não foi apresentado como veto universal. |

## Aula 2 · As fases no Gráfico

| Tempo em 2.mp4 | Leitura da aula |
|---|---|
| 00:26–01:08 | O professor chama de fractais as ondas menores dentro de uma perna maior. Uma correção local pode ter direção diferente do movimento amplo. |
| 01:19–02:38 | No desenho iniciado embaixo, a sequência é 1 acumulação, 2 participação na alta, 3 distribuição, 4 participação na queda. O professor desenha oscilações menores dentro das pernas. |
| 03:00–04:02 | Ao começar pelo alto no gráfico, inverte a leitura. Agora 1 é distribuição, 2 queda, 3 acumulação e 4 alta. Repete a contagem dentro do movimento maior. |
| 04:15–04:46 | O que parece uma fase 3 pode preceder uma queda ou dar lugar a uma nova subida. O professor admite que o desenho previsto pode não se completar e retoma a orientação de aguardar se as fases forem ilegíveis. |
| 04:58–05:25 | Para uma perna ascendente, procura compras em fundos. Para uma descendente, vendas em topos. |

**Relação com as aulas anteriores.** A descrição em três etapas acompanha uma direção até seu extremo. A contagem de quatro inclui a perna de volta. É uma leitura conjunta provisória. Registrar a escala, a região de partida e o sentido do deslocamento evita atribuir uma direção fixa ao número da fase. O vídeo não define quantos candles separam as escalas.

## Aula 3 · A melhor região de suporte e resistência

| Tempo em 3.mp4 | Leitura da aula |
|---|---|
| 00:08–01:35 | O professor relata esperas por retornos que não aconteceram e uma entrada que considerou arriscada pela volatilidade. Há mudança de ativo no vídeo. Não transportar as marcações do início para o exemplo de USD/CAD. |
| 01:45–02:05 | Identifica os extremos e propõe observar se o preço chega exausto. Retoma o exemplo de exaustão da aula 1. |
| 02:06–02:52 | Em USD/CAD, abre M15, verifica máxima e mínima do candle anterior e observa que o atual ainda não as ultrapassou. Considera também uma região próxima de contato entre candles. Isso não estabelece um novo mínimo de toques. |
| 02:53–03:49 | De volta ao M1, mostra pares de linhas horizontais. Desenha alternativas de reação e de rompimento com retorno à região, usando os termos throwback e pullback. A força atribuída à faixa não garante que ela vá segurar o preço. |
| 04:49–04:54 | O preço chega à faixa superior. Em 04:51, a tela mostra USD/CAD, 1m e a venda de US$ 25. O contador indica tempo de compra. Não comprova entrada no primeiro instante de um novo candle. |
| 05:18–05:35 | Ao rever o movimento, o professor aponta vendedores e chama a formação de harami de baixa. Em 05:35 aparece o resultado de +US$ 20. É um exemplo isolado. A descrição posterior não comprova que o padrão já estava fechado na entrada. |

### Casos para a revisão após o módulo

- **Mesma onda, pontos de partida diferentes.** Reproduzir a aula 2 a partir do fundo e do topo. A numeração pode mudar sem alterar a posição observada dos extremos. Não prever automaticamente uma reversão ao contar até três.
- **M15 com o aplicativo mantido em M1.** Avaliar a reconstrução do último quarto de hora completo com 15 candles M1 consecutivos, do mesmo ativo e alinhados ao relógio da plataforma. Exemplo: às 09:07, usar 08:45 a 08:59 para a vela anterior. A máxima e a mínima de 09:00 em diante ainda são provisórias.
- **Limite da captura visual.** A geometria normalizada de cada vela não preserva o nível de preço entre quadros. Exigir uma escala comum ou calibrada antes de comparar extremos. Com lacunas, mudança de ativo ou horários incertos, marcar M15 como indisponível. Não substituir o quarto de hora anterior pelos últimos 15 registros móveis.
- **Reprodução sem antecipação.** Congelar o exemplo em 04:51. Verificar quais candles estavam fechados e se o método do projeto teria aguardado mais um fechamento. Comparar depois com 05:35. Preservar a regra do usuário de entrada na abertura seguinte. A aula não especifica os limites do harami nem autoriza substituir os martelos.
- **Questão em aberto.** Quando a perna local sobe até uma resistência M15, a aula 2 privilegia fundos na alta e a aula 3 mostra uma venda na região superior. Investigar quais evidências distinguem correção, exaustão e rompimento antes de definir a prioridade. Manter em aberto também a relação entre referência M15 e os três toques espaçados em M1.

## Aula 4 · Método Wyckoff

| Tempo em 4.mp4 | Leitura da aula |
|---|---|
| 00:38–00:58 | O professor nomeia as quatro fases do desenho iniciado no fundo da aula 2. Acumulação → markup (alta) → distribuição → markdown (baixa). |
| 01:00–02:30 | A fala alterna os termos sobrecompra e sobrevenda. Em 01:54 o professor corrige o desenho. A sequência adotada aqui segue o desenho corrigido e o diagrama de 03:48, com acumulação embaixo e distribuição em cima. |
| 02:45–03:30 | Ressalva que o gráfico pode sair da sequência ilustrada. Apresenta oferta e demanda, causa e efeito, esforço e resultado. |
| 04:05–04:29 | Em 04:15, o diagrama distingue reacumulação no meio da alta e redistribuição no meio da baixa. A narração usa “acumulação” também para pausas intermediárias. |
| 04:39–05:05 | Ao explicar um pullback de baixa, relaciona o retorno à faixa que precedeu a queda. Para rever o RRC da aula 1.1, registrar a faixa de origem, a saída, o retorno e a eventual retomada separadamente. |
| 05:13–05:49 | O professor marca pausas em AUD/CAD, com gráfico de 5 minutos. Em 05:44 há candles abaixo da última faixa e retorno à borda. A seta descendente à direita projeta uma continuação. O trecho desenhado no espaço vazio não é resultado observado. |
| 06:20–06:40 | O professor associa volume e atuação de grandes participantes ao deslocamento. Não especifica uma medida de volume, limiar ou regra reproduzível para identificar esses participantes. |

### Como comparar pausas semelhantes

Hipóteses para rotular exemplos em retrospecto. Durante a pausa, registrar somente a direção anterior e os limites observáveis. Deixar a classificação em aberto até haver evidência posterior.

| Movimento anterior | Movimento posterior sustentado | Hipótese no vocabulário do diagrama |
|---|---|---|
| Alta | Alta | Reacumulação |
| Alta | Baixa | Distribuição |
| Baixa | Baixa | Redistribuição |
| Baixa | Alta | Acumulação |

**Relação com as aulas 1.2, 2 e 3.** Uma faixa ainda em formação pode terminar em continuação ou reversão. A resistência M15 da aula 3 localiza uma região de interesse. A chegada do preço ali, por si só, não distingue distribuição de reacumulação. Se o ciclo local continuar ilegível, permanece a orientação de aguardar da aula 1.2.

**Teste futuro.** Congelar o gráfico em 05:44, ignorar a seta e registrar as hipóteses ainda possíveis. Comparar com exemplos M1 de retorno para dentro da faixa e de continuação abaixo dela. Definir após o módulo o que conta como saída sustentada e em qual fechamento isso pode ser conhecido. O gráfico M5 serve de ilustração, sem transferir durações diretamente para M1.

**Limites da captura.** Manter o cenário atual sem indicadores. A amplitude em pixels mede distância visual e não fornece o volume negociado. A eventual inclusão de volume depende de identificar a fonte e o significado das barras para o ativo observado. Atribuir intenção a participantes específicos continua fora do que a imagem permite verificar.

## Revisão conjunta das sete aulas

A aula 1.1 descreve **onde** observar o preço em uma lateralização. As aulas 1.1.2 e 1.2 acrescentam **quando** essa observação é útil para a metodologia. Manter separadas três perguntas.

1. **Direção** — os extremos sobem, descem ou oscilam entre bordas na escala analisada?
2. **Ciclo local** — há transição observável entre faixas com um deslocamento direcional entre elas? Ou o preço permanece na mesma faixa sem progressão?
3. **Qualidade da leitura** — há velas suficientes e continuidade da captura para distinguir os dois casos?

Os nomes das fases descrevem a interpretação do professor. A captura M1 mostra preços em pixels. Ela não permite verificar diretamente quem está comprando ou vendendo. Tampouco há equivalência definida entre tendência terciária e uma quantidade fixa de candles M1.

### Exemplos para comparar ao final do módulo

| Referência | O que verificar na reprodução progressiva |
|---|---|
| 1.1.2 · 03:11 | Os retângulos aparecem em alturas diferentes. Identificar em qual fechamento já se distinguem a faixa inicial, o deslocamento e a faixa seguinte. Preservar a leitura do trecho amplo em separado. |
| 1.2 · 02:51 | Dentro do retângulo, sombras e corpos se sobrepõem. Mesmo que a regra de três toques identifique níveis, a ausência de ciclo deve manter a simulação em WAIT segundo a orientação atual. |
| Falha de captura ou zoom com poucos candles | Registrar leitura insuficiente separadamente de ausência de ciclo. Em ambos os casos, a proposta conservadora é aguardar. |

**Hipóteses para validar após o módulo.** Comparar a sobreposição entre faixas, o deslocamento dos fechamentos em unidades de amplitude local e a frequência de corpos pequenos com pavios. O professor não fixou limiares, número de ciclos necessários, duração máxima de uma faixa ou momento exato de saída de WAIT. Evitar usar a formação futura da segunda faixa para justificar um sinal anterior.

## Proposta provisória para a implementação após o módulo

1. **Separar pivôs locais e ondas.** Preservar os extremos detectados em `analysis/pivos.py`. Construir uma sequência alternada para analisar estrutura. Entre dois topos sem fundo confirmado, manter o mais alto como candidato e aplicar o inverso aos fundos. Um candle com os dois extremos não revela a ordem intraminuto.
2. **Classificar o contexto antes de desenhar LTA ou LTB.** Comparar pelo menos dois topos e dois fundos alternados no mesmo quadro. No eixo Y da tela, preços maiores ficam acima, com Y menor. Evitar comparar coordenadas brutas de capturas com escalas diferentes. As proporções do corpo em `models/candle.py` descrevem formato, não preço.
3. **Separar cálculo e exibição.** Usar os dois tipos de pivô no cálculo. Na prévia, destacar fundos na alta e topos na baixa. Oferecer a visão completa para conferência. Avaliar inclinação por candle em unidades de amplitude local, pois os graus na tela mudam com o zoom.
4. **Acompanhar rompimentos por etapas.** Registrar saída, retorno à zona e retomada separadamente. Se a faixa for recuperada, reavaliar a hipótese. A aula não fixa prazo, tolerância nem se basta um pavio para romper.
5. **Registrar contexto ao lado da simulação atual.** Comparar os sinais de `analysis/zones.py` com e sem o filtro em dados posteriores. Preservar os martelos e a abertura do minuto seguinte até validar mudanças. Candle de força e martelo são características distintas.

| Caso de teste | Resultado esperado na proposta |
|---|---|
| Topos e fundos sobem juntos | Alta. Destacar os fundos e observar a distância à resistência anterior. |
| Topos e fundos caem juntos | Baixa. Destacar os topos e observar a distância ao suporte anterior. |
| Oscilações repetidas entre duas bordas estáveis | Lateral. Manter as duas regiões visíveis e verificar o ciclo local antes de avaliar sinais. |
| Topo mais alto e fundo mais baixo, ou dados incompletos | Contexto indefinido. Evitar classificar automaticamente como lateral. |
| Candle amplo alcança topo anterior após indecisão | Registrar possível exaustão. Sem concluir continuidade ou reversão pela amplitude isolada. |
| Saída da faixa sem retorno | RRC incompleto. Não antecipar retração nem continuidade. |
| Pivô em 10:00 com duas velas posteriores exigidas | Só permitir uso após o fechamento das velas de 10:01 e 10:02. Uma simulação na abertura de 10:01 não pode usar esse pivô. |
| Mesmo trecho com zoom diferente | Conferir estabilidade da classificação quando os mesmos pivôs continuam legíveis. |

## Pontos a confrontar com as próximas aulas

- Critério para ignorar pequenas oscilações e distinguir tendência maior de correção local.
- Tolerância para extremos equivalentes, tamanho mínimo de corpo e definição de falso rompimento.
- As regras do projeto de três toques espaçados e duas velas de confirmação por lado são escolhas prévias. Estas aulas não especificam esses números.
- Verificar exemplos com reprodução progressiva, ocultando velas futuras. Registrar separadamente o horário do extremo e o horário em que ele ficou conhecido. Os exemplos ilustrados não medem taxa de acerto.
**Implementação experimental dos cortes horizontais.** Dois corpos em sentidos opostos atravessando o centro do nível em dez velas descartam a marcação e o crédito daquela região na qualidade. A margem em cada lado é 15% da altura mediana, no mínimo um pixel. Pavios não contam. No recorte original sem linhas restou a resistência superior. A regra numérica é hipótese do app.
