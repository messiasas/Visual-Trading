# Etapa 3 · Contatos em diagonais M1

## Precisão das bordas dos corpos

O usuário rejeitou a reta amarela que atravessa dois corpos entre os apoios. Para LTA usar bases, para LTB usar topos. Tolerância experimental de 7% da altura mediana limitada ao intervalo de 2,5 a 5 px, ajuste máximo de 2,5 px e sem bônus por pavio. Separar a suspensão da reta como apoio da confirmação de quebra e do segundo corte significativo. A projeção pode ser suspensa antes de existir RRC.

- f89d72b4. A busca ampliada já encontrava a azul isoladamente. Após ajuste, apoios próximos de (148,530), (569,371) e (815,281). A anotação ocultou uma vela verde. Conferência com a borda recuperada também manteve a diagonal.
- 8c21e39c. A busca local deslocava a reta em cerca de 12 px e ainda atravessava o corpo intermediário. Agora a azul aparece antes das três últimas colunas analisadas. Com os corpos finais além da projeção, nenhuma LTA ativa. Amarela descartada. Recortes estáticos com anotações, sem histórico da sessão.
- Regressão do print 5 manteve a LTA até a quebra e excluiu as duas setas azuis como contatos da antiga LTA. No 6 com reposição, a LTB antes usada para direção não passa no filtro. A LTA rompida segue candidata, mas a tendência indefinida bloqueia o RRC. No 4 o segundo retorno perdeu a referência. Reavaliar em imagens sem desenhos. 172 testes passaram, sem validação ao vivo.

Primeira base de comparação manual em simulação. As referências do usuário são sobre o contato. Nenhum caso está rotulado como entrada liberada. Preservar o veto M1 e exigir fraqueza ou exaustão. Não usar o resultado da vela seguinte.

## Referências para repetir o diagnóstico

Coordenadas aproximadas em pixels dos originais, origem no canto superior esquerdo. Os pontos definem a diagonal desenhada pelo usuário para conferência, não são âncoras disponíveis ao detector. A abertura é lida na borda do corpo seguinte, com projeção da linha na nova coluna. Diferenças de poucos pixels são incertas por causa das marcações. Não converter essas distâncias em uma tolerância fixa.

| Print e prefixo | Linha desenhada | Coluna x | Referência do usuário |
|---|---|---|---|
| 4 · 2b838cda | (550,774) a (1196,683) | 1051 e 1135 | Dois retornos por baixo da antiga LTA. Separar o segundo fechamento da abertura do pequeno doji. |
| 5 · 41c28a8c | (403,609) a (1671,310) | 1184 | Seta vermelha. Estudar excursão abaixo da LTA e abertura seguinte junto à linha. |
| 5 | mesma | 1254 e 1264 | Amarela. Corpos atravessam a linha em sentidos opostos. Segundo corte significativo invalida. |
| 5 | mesma | 1284 e 1365 | Azuis. Descartar os dois contatos com a antiga LTA. Não proibir uma região independente só por aparecer na mesma coluna. |
| 6 · 6f62e6c7 | (401,538) a (1712,336) | 1047 | Reteste por baixo. Pequeno excesso do corpo é tolerado. Separar passagem da máxima e abertura posterior. |
| 15 · b3af1571 | (196,829) a (1711,139) | 1273 e 1284 | Reteste com pressão compradora. Avaliar na virada de 1273 para 1284. O avanço de 1284 só é conhecido depois. |

## Reprodução isolada antes de alterações

Recortes BGR até x+5 inclusive, sem cabeçalho e rodapé, atenuando anotações vermelhas por cor. ler_candles, últimas 60 detecções, analisar_estrutura, classificar_grafico e classificar_tendencia sem estado anterior ou M15. Inspeção de selecionar_regiao usando fechamento como aproximação do preço inicial. Sem relógio, sem painel ao vivo. Em separado, fluxo_chegada até o toque inclusive, com nível manual de resistência nos retornos e suporte na LTA. Essa leitura auxiliar não foi emitida pelo painel.

| Ponto | Resultado observado | Limite da interpretação |
|---|---|---|
| 4 | Primeira leitura parou em x1038. Na segunda faltou x1123 e a nota foi RUIM. Repondo os corpos visíveis omitidos, MÉDIO com TRANSIÇÃO e depois INDEFINIDA. Sem LTA. | Fluxo auxiliar Pouco fluxo nos dois pontos com reposição. Fechamentos a cerca de 3 e 1 px da diagonal. Abertura do doji incerta. |
| 5 vermelha | MÉDIO, INDEFINIDA, sem LTA. Fluxo auxiliar Pouco fluxo ao fechar. | Corpo termina cerca de 7 px acima, mínima cerca de 13 px abaixo, abertura seguinte perto de 1 px da linha. Fluxo no fechamento não serve para justificar a passagem anterior. |
| 5 amarela e azuis | BOM, INDEFINIDA nos cortes. Depois ALTA, com LTB e SUPORTE respectivamente nas consultas de região. | Os corpos vão cerca de 15 e 13 px além da diagonal. A ausência da LTA desde antes não comprova que o app a invalidou corretamente. |
| 6 | Leitura automática parou em x981. Repondo quatro velas omitidas, MÉDIO, INDEFINIDA, sem LTA e fluxo auxiliar inconclusivo. | Fechamento cerca de 2 px acima, máxima cerca de 16 px acima e abertura seguinte cerca de 6 px abaixo da diagonal. |
| 15 | RUIM, tendência bloqueada, sem LTA no retorno. Fluxo auxiliar Ganhando força em x1273. | Fechamento a cerca de 1 px da linha e abertura seguinte a cerca de 8 px. Sem fraqueza ou exaustão demonstrada. |

Reposição diagnóstica por largura de corpo e extensão vertical nas colunas conhecidas 1051 e 1123 do 4 e 994, 1007, 1034 e 1047 do 6. As imagens anotadas podem ocultar pixels. Não atribuir as lacunas à captura normal sem repetir em originais limpos.

## Próximos testes propostos

1. Conferir continuidade das colunas e recuperar a diagonal antes do contato. No 5, a primeira âncora em x403 está fora das últimas 60 velas. Comparar linhas mantidas entre quadros com detecções isoladas. Separar direção M1 da função local da linha.
2. Preservar a identidade da linha rompida no reteste. Comparar pequenos excessos do 6 com cortes do 5, inclusive separados. Hoje rompimento_recente identifica quebra, mas a busca de RRC em selecionar_regiao percorre zonas horizontais.
3. Avaliar fechamento e abertura contra a linha projetada em cada instante, independentemente de reconhecer um padrão. Incluir o último impulso na força de chegada à abertura. Ausência de classificação não comprova fraqueza.
4. Para pavio, projetar limite externo só com pavios anteriores. Guardar tempo da primeira aproximação, distância à linha dos corpos e ao limite externo, força disponível naquele instante e recuo posterior separado. Sem tempo ou limite verificável, deixar indeterminado. Os quatro prints não validam o gatilho nos primeiros 30 s.

## Após a correção

Decisão do usuário aplicada à prévia. A busca adicional considera até 120 fechadas visíveis e três apoios com até 45 intervalos entre eles. Usa até 46 colunas a partir do terceiro apoio. A tendência local continua com 60. Quando os pivôs estão indefinidos, uma diagonal longa isolada com apoio recente pode indicar direção, respeitando os bloqueios de qualidade e de compressão. A direção dos pivôs continua obrigatória para uma entrada simulada.

Limites experimentais. Primeiro fechamento além de 20% da altura mediana de referência (mínimo 2 px) retira a função anterior. Segundo corpo atravessando a faixa com abertura e fechamento além das margens opostas descarta a diagonal, mesmo sem consecutividade. Um pavio não conta. A linha é reconstruída com os apoios visíveis, sem garantia quando saem do quadro.

RRC LTA é teto, RRC LTB é piso. Procurar afastamento pelo corpo de pelo menos 0,4 altura e aproximação de 0,3 nas últimas 16 fechadas. Exibir a origem na prévia e manter o filtro RRC em Testes. O retorno diagonal é observação independente do padrão, sem disparo de entrada. Fluxo de chegada passa a considerar a função de suporte ou resistência dessas linhas.

- Print 5 em 25 passos pelo painel com captura e ponto ativo simulados, usando o fechamento como aproximação da abertura e y 423 na seta vermelha. LTA presente de x1123 a x1244 (13 fechamentos), com ALTA e LTA na vermelha. Em x1254 sai das ativas e fica como rompida. Em x1264 deixa de ser candidata a retorno e não reaparece até x1365. Nas azuis foram selecionadas LTB e SUPORTE independentes. A tendência começou em BAIXA, passou por TRANSIÇÃO e virou ALTA antes da vermelha. Conferir estabilidade ao vivo.
- Prints 4 e 6 em recortes isolados com reposição das colunas descritas acima. O 4 recuperou a diagonal rompida, mas TRANSIÇÃO e INDEFINIDA bloquearam a região. O 6 selecionou RRC LTA com BAIXA na abertura estimada em y 442. No 15 o gráfico permaneceu RUIM e a diagonal encontrada diverge da manual.
- 171 testes automatizados passaram, incluindo apoios distantes, cortes separados, pequeno excesso, retorno espelhado e mudança de escala. Sem gravação ou sessão ao vivo. Próximo teste em M1 sem desenhos sobre as velas, acompanhando a linha antes da quebra, no retorno e após o segundo corte. A passagem no primeiro meio minuto permanece pendente.
