# Pauta de discussão do Visual Trading

**[Módulo 7 · aula 2](04-candles.md).** Comparar os martelos de 06:05 e 06:27 considerando cor, perda de força e posição do corpo. Em 18:25–19:55, rever o engolfo e o doji anterior que limitou o avanço. Acompanhar se o professor diferencia a cor da última vela da cor predominante da perna.

**[Módulo 7 · aulas 1 e 1.1](04-candles.md).** Verificar nas próximas demonstrações o que completa o preenchimento do pavio, a cor do enforcado comentada em 09:09 da aula 1.1 e quando o professor considera a reação confirmada. Comparar o martelo de alta da aula com o formato usado pelo candidato CALL da simulação.

**[Referências de candles](04-candles.md).** Acompanhar no curso a distinção entre formato e contexto, especialmente martelo e enforcado, a contenção de corpos ou sombras no harami e o instante em que cada sequência fica completa. Ver guia Hunter, pp. 4–7 e 16–21, e Bíblia, pp. 40–41, 111, 116, 137–138 e 156.

**[Módulo 6 · aulas 1.1 a 2](03-movimento-dos-precos.md).** O usuário confirmou o foco na tendência terciária em M1 e descartou acrescentar zonas H4 ao app. Para a revisão futura, distinguir retorno imediato de reteste após afastamento (1.2), impulso sustentado de disparo final (1.3) e a leitura de exaustão da operação contra a alta mostrada no CAD/JPY (2). Manter o veto a sinais contra a tendência M1.

**Decisão do usuário para candles irregulares.** Quando os candles são muito irregulares, mas há um suporte, resistência, LTA ou LTB de excelente qualidade, a nota é MÉDIO. A avaliação prossegue para tendência, região e sinal. A entrada nesse cenário exige um candle-chave na própria região. RUIM continua bloqueado. Para discussão futura, definir como medir a clareza e o respeito à região que justificam essa nota.

**Decisão do usuário.** Manter o comportamento atual enquanto a metodologia está em definição. Os exemplos das aulas servem para debater alternativas. As perguntas abaixo continuam abertas, inclusive quando notas anteriores descrevem propostas de implementação.

| Tópico | O que discutir no app atual | Questão para uso futuro |
|---|---|---|
| Gráfico | Comparar as notas humanas com as do app quando há pavios e corpos irregulares, mas regiões ou diagonais bem respeitadas. | Quais motivos ajudam a distinguir MÉDIO de BOM durante uma transição? |
| Tendência | No AUD/CAD da aula 2, separar a correção da alta mais ampla. No EUR/AUD da aula 3, verificar qual diagonal foi rompida e qual continuou válida. | Como distinguir correção, perda de força e reversão sem antecipar o fechamento? Como interpretar uma linha curta quando há conflito com M1? |
| Região | Rever o antigo topo que coincide com um fundo na aula 2 e comparar com níveis atravessados por vários corpos. | O que confirma uma troca de função após rompimento e retorno? |
| Candle-chave | Distinguir o martelo citado pelo usuário do doji marcado pelo professor na aula 3. O critério de escolha desse doji ficou para outra aula. | Quais padrões, em quais regiões e com qual confirmação podem ser considerados sinais? |

Em cada discussão, separar a explicação do professor, a decisão do usuário e a hipótese a testar. Distinguir o que já era visível no momento da leitura das marcações feitas depois do resultado. Preservar a simulação e o veto vigente contra a tendência M1.

## Questões das aulas 3.1 e 4 do módulo 5

- Quando o suporte citado está fora do print, como distinguir contexto ausente de região pouco clara? Na aula 3.1 o professor recorre a um fundo de cerca de 1h15 antes.
- Como comparar a profundidade do último repique com os anteriores e distinguir continuação da queda de uma nova faixa após perder a LTA?
- Na aula 4, o que caracteriza distância relevante da borda? Que evidências já existiam antes do fechamento e quais dependeram da abertura seguinte? Manter separadas a leitura de canal e a de linha curta.

## Aula 4.1 · questões sobre rompimento

- Quais extremos já estavam identificados ao calcular os 50%? Comparar a faixa superior com a amplitude completa sem usar um fundo conhecido só mais tarde.
- Como distinguir uma primeira chegada após queda prolongada de uma nova aproximação após repique limitado? Em que momento há evidência para considerar que um suporte rompido passou a atuar como resistência?
- Separar a nota de qualidade, a hipótese de rompimento e o candle-chave. As anotações do professor não alteram a decisão do usuário sobre MÉDIO.

## Aulas 5 e 6 · chegada e convergência

- Comparar os dois spinning tops do EUR/USD. Qual movimento perde força em cada caso? Como distinguir desaceleração seguida de pausa daquela seguida de reversão?
- No GBP/JPY, quais referências seriam identificáveis antes do resultado? Quanto histórico seria necessário para localizar o topo de origem da LTB?
- Como registrar uma região com várias referências sem confundir a qualidade da região com a confirmação pelo candle-chave? A entrada na mesma vela relatada na aula 6 não muda o momento preferido pelo usuário.

## Registros detalhados

**Ajuste autorizado após o diagnóstico de cinco toques.** Nas horizontais, contar desde o primeiro contato disponível, inclusive ao avaliar a inversão. Dois corpos cruzando o centro descartam a região mesmo com a mesma cor ou separados por dez ou mais velas. Folga experimental de um pixel por lado. O mesmo critério vale para as horizontais avaliadas na nota. O filtro não conta pavios nem impede sozinho um pullback após um corte. No recorte de 59 velas, saiu a faixa 416–441 e permaneceu 517–528. A reprodução dos exemplos não substitui validação ao vivo.

**Critério do usuário · 5 toques / inversão.** Um único corpo pode romper a região e o preço pode retornar para um pullback. A partir do segundo corpo cortando o meio da mesma região em disputa, invalidar o nível mesmo que tenha muitos contatos. Pavios isolados ficam de fora. No print de máxima 1,048565, o app selecionou a faixa y=416–441, com cinco contatos agrupados em duas visitas. Os corpos em x≈469, 486 e 522 cruzam o meio. A tolerância de 14,775 px por lado deixou passar a disputa. Para futura validação, distinguir toque, corte e nova visita. A regra de dez velas e sentidos opostos é uma hipótese do código, não uma exigência do usuário.

**Decisão do usuário sobre o caso das duas horizontais sob LTB.** O suporte inferior foi rompido. Neste exemplo, o retorno imediato da vela verde não descaracteriza o rompimento. Não foi definida inversão automática para resistência nem uma regra geral para outros casos.

**Caso observado no app · duas horizontais sob LTB.** Em dois recortes sem referência M1, a reprodução detectou LTB de três contatos e nota RUIM. Isolando as zonas, o suporte superior já estava rompido. O inferior ficou pendente com o primeiro fechamento abaixo e depois foi descartado por dois cortes opostos de corpo. Debater a diferença entre mostrar uma região histórica até a ruptura e mantê-la ativa. A recuperação verde só pode ser considerada depois de observada. Sem mudança de regra.

- [Módulo 4 · Estrutura e ciclo](01-estrutura-e-ciclo.md) reúne a metodologia do usuário, as sete aulas recebidas e o histórico de decisões.
- [Módulo 5 · Tendências](02-tendencias.md) reúne as dez aulas recebidas, com tempos, exemplos gráficos e ressalvas.
- [Coleta de exemplos](coleta.md) descreve como consultar as classificações e os motivos humanos para comparar casos.
