# Visual Trading · Contexto para continuar o projeto

## Ponto de retomada

**Cinco pavios revistos após fechamento.** [Conferência histórica](docs/aulas/coleta.md#escolha-congelada). O ponto simulado 02 ficou acima da máxima e o 05 dentro do corpo. Não contabilizar os segundos como observados. Continua pendente a validação intravela.

**Testes · print no fechamento M1.** [Escolha congelada](docs/aulas/coleta.md#escolha-congelada). Entrada e direção definidas no momento original, captura após confirmar a mesma vela fechada. Cinco aberturas históricas refeitas. Usuário identifica RRC no exemplo 01, avaliação automática continua pausada. 178 testes passaram. Pendente conferir a virada ao vivo.

**RRC pausado · [abertura e pavio em simulação](docs/aulas/coleta.md#simulação-de-abertura-e-pavio).** Círculo de abertura e ponto de pavio antes de 29 s, sem depender de padrão. Filtro Modalidade em Região e fluxo. 176 testes passaram. Cinco exemplos de abertura histórica e cinco de pavio com movimento e tempo simulados. Coleta passiva sem marcador confirmado junto à borda direita. Pendente validar ao vivo o momento da marca em cada modalidade. Não acionar botões da plataforma.

**Etapa 3 · precisão das diagonais.** [Dois recortes da LTA azul e amarela](docs/aulas/contatos-etapa-3.md#precisão-das-bordas-dos-corpos). A busca local e a ampliada exigem proximidade dos corpos. A azul foi recuperada e a amarela rejeitada. Print 5 preservado. No 6 a tendência ficou indefinida e o RRC não foi exibido. 172 testes passaram. Próximo passo é validar as diagonais ao vivo sem anotações.

**Etapa 3 · print 5 e RRC diagonal implementados na prévia.** [Resultados e limites](docs/aulas/contatos-etapa-3.md#após-a-correção). 171 testes passaram. Em 25 quadros simulados da imagem, LTA presente até a quebra e descartada após o segundo corte. RRC LTA no 6 com colunas recuperadas. Validar ao vivo a estabilidade da tendência, o descarte da linha e os retestes antes de avançar para gatilhos de abertura ou pavio. Nenhuma ordem.

**Etapa 3 iniciada · [comparação dos prints 4, 5, 6 e 15](docs/aulas/contatos-etapa-3.md).** Sem recuperação da LTA de referência nos contatos em leitura isolada. Lacunas nos prints anotados 4 e 6. Primeiro testar continuidade da diagonal antes do contato, usando 5 como contraste entre respeito e invalidação. Separar abertura e pavio sem depender do padrão. Sem mudanças no app ou validação ao vivo.

**Seletividade · critérios esclarecidos pelo usuário.** [Decisões após os 17 prints](docs/aulas/04-candles.md#decisões-após-a-primeira-série). Primeiro validar contato e seleção das diagonais, comparando pequeno excesso no RRC com dois cortes significativos mesmo separados. Exigir fraqueza ou exaustão, sem veto universal pela cor. Pavio perto ou além do limite externo nos primeiros 30 s. Manter padrões, priorizar estrela, pião e martelos. Apenas documentação atualizada.

**Seletividade · primeira série de 17 prints externos.** [Referências e dúvidas](docs/aulas/04-candles.md#referências-do-usuário--17-prints-externos). Validar primeiro a distinção entre padrão fechado, abertura na linha e passagem intravela. Contrastar 1 e 8 com exemplos recusados do app antes de mudar critérios ou Testes. Apenas análise visual e documental. Preservar veto M1.

**Testes · seleção por aba.** Selecionar todos e Limpar aba afetam só a aba aberta. Limpar filtros continua global. 169 testes passaram, incluindo a seleção nas três abas. Próxima conferência em sessão de captura ao vivo.

**Testes · seleção conjunta.** O usuário substituiu o atalho Só entradas por filtros simultâneos de Gráfico, Tendência, Região, Candle-chave e Entrada opcional na primeira aba. [Coleta](docs/aulas/coleta.md). Passaram 169 testes automatizados, incluindo captura com AGUARDAR quando Entrada está desmarcada. Falta conferir a seleção em sessão ao vivo.

**Destaque nos prints de Testes.** Moldura lilás e nome da formação fechada projetados na escala atual, excluindo o M1 aberto. Passaram 168 testes automatizados. Próxima conferência em print ao vivo de padrão com várias velas.

**Desempenho com quatro gráficos M1.** [Captura e validação ao vivo](docs/aulas/coleta.md). Quatro prévias abertas durante 125 segundos na rodada final, mediana de 0,50 a 0,51 s entre análises por gráfico. Oito viradas registradas sem repetição, seis fechamentos visíveis de imediato e dois recuperados somente para histórico. Limite de 1,5 s, veto M1 e proibição de entradas retroativas preservados. 167 testes passaram. Sem reprodução de gravação, envio de ordens ou alteração da estratégia. Próxima validação em simulação com Testes ativo e conferência da leitura da última vela no primeiro quadro da nova coluna.

**Quatro gráficos simultâneos.** Corrigida a abertura do terceiro painel e da prévia em [captura por janela](docs/aulas/coleta.md). Outra janela disponível em todos os painéis, com seletor compartilhado. 165 testes automatizados passaram. Teste ao vivo curto com quatro janelas da IQ Option e quatro prévias abertas, 59, 59, 60 e 57 candles na última leitura. Sem gravação, prints ou ordens. A atualização ficou mais lenta com quatro análises. Próxima validação em simulação durante várias viradas M1, medindo intervalos por painel e eventuais viradas perdidas.

**Testes · retorno de Só entradas.** Antes de iniciar a sessão, Voltar ou Esc recupera a aba e as seleções anteriores. Conferido com teste de interface usando BOM e Martelo em abas diferentes. Passaram 165 testes automatizados. Próxima conferência manual com o atalho Esc na janela de Testes.

**Painel lateral por etapas.** Quadros separados e numerados com rolagem. A ausência de região interrompe Candle fechado e Entrada, inclusive nos filtros, sugestões da IA e marcações. Sem padrão, Entrada fica oculta. [Critérios](docs/aulas/04-candles.md). Passaram 164 testes automatizados. Conferida a rolagem em prévia simulada de 960 × 400. Próxima validação ao vivo em simulação com região aparecendo e desaparecendo durante o M1. Sem reprodução de gravação nesta etapa.

**Módulo 7 · oito ajustes autorizados em simulação.** [Candle fechado e Entrada](docs/aulas/04-candles.md) integrados à virada M1, com veto por tendência. [Testes e IA local](docs/aulas/coleta.md) com novas opções e avaliação de Candle. Passaram 163 testes, incluindo sequências sintéticas espelhadas para COMPRA e VENDA. Prévia e atalho Só entradas conferidos com dados simulados. Sem reprodução de gravação ou validação ao vivo nesta etapa. IA consultiva de Gráfico com 99 exemplos, demais categorias aguardam avaliações com medidas. Próximo teste em simulação ao vivo com Só entradas, depois comparar padrões em AGUARDAR e a posição da legenda na virada. A revisão integral do módulo aguarda o fim dos envios.

**Módulo 7 · aula 2 registrada, cinco aulas recebidas.** Aviso sobre cor realizado. Em 04:23–06:33, o professor espera diante do martelo vermelho na queda e considera compra com martelo verde após perda de força. Comparar posição dos corpos em 06:05 e 06:27. Ver [notas](docs/aulas/04-candles.md). Acompanhar se há outras condições para a mesma cor nos próximos exemplos. Aguardar o fim dos envios para revisão.

**Módulo 7 · quatro aulas registradas.** [Aulas 1.2 e 1.3](docs/aulas/04-candles.md) sobre pavios, volatilidade, força, impulsão e exaustão. Em 1.3, 05:00–05:20, o professor descreve venda em exaustão no suporte. Segue pendente o aviso sobre comparação explícita das cores. Aguardar próximas aulas.


**Módulo 7 · aulas 1 e 1.1 registradas.** [Notas de candles](docs/aulas/04-candles.md) com tempos, leitura barra a barra, preenchimento de região, seis padrões destacados e comparação com os PDFs e a simulação. Nas próximas aulas observar cor, pavio e instante de confirmação. A revisão conjunta aguarda o fim dos envios.

**Referências para o curso de candles.** Três PDFs indexados em [notas de candles](docs/aulas/04-candles.md), com os 16 padrões Hunter e comparações com a Bíblia dos Candles. Aguardar as aulas para confrontar exemplos e definições, especialmente harami, nomenclatura dos martelos e momento de confirmação. Preservar o foco na tendência terciária M1 e aguardar o fim dos envios para a revisão integral.

**Fluxo de chegada · aula 1.3.** Cinco padrões no painel junto a SUPORTE e RESISTÊNCIA e registro no rodapé dos novos prints quando há leitura. Regras experimentais em [movimento dos preços](docs/aulas/03-movimento-dos-precos.md). 154 testes automatizados passaram. Próxima validação em simulação ao vivo com uma expansão isolada e uma sequência sustentada, nos dois sentidos. Aguardar validação do usuário.

**RRC horizontal · aula 1.2.** Reativado como candidato visual em Região, Testes e avaliações. Exige afastamento, recuo, retomada e retorno ao nível. Parâmetros experimentais em docs/aulas/03-movimento-dos-precos.md. 151 testes passaram. Rodapés de 42/42 prints legíveis. Falta validar em simulação ao vivo uma volta imediata e um retorno após oscilação nos dois sentidos. Aguardar validação antes de implementar outras sugestões.

**Módulo 6 · aulas 1.2, 1.3 e 2 registradas.** Cinco vídeos recebidos. O usuário considera boa a leitura atual da tendência terciária em M1 e descartou incluir zonas de impacto H4 no app. [Notas](docs/aulas/03-movimento-dos-precos.md) sobre retorno após afastamento, cinco formas de chegada e exaustão versus absorção no CAD/JPY. Seguir com as próximas aulas e aguardar a indicação de fim dos envios para a revisão conjunta.

**Módulo 6 · movimento dos preços.** Aulas 1.1 e 1.1.2 registradas em [movimento dos preços](docs/aulas/03-movimento-dos-precos.md). EUR/USD, fases e RRC, zona de H4 observada em M1 no USD/JPY. Nas próximas aulas, registrar exemplos, tempos, ressalvas e relações com as anteriores. A revisão conjunta aguarda o usuário indicar o fim dos envios.

**Região enfraquecida.** Opção A aplicada ao painel para venda forte chegando ao suporte e compra forte chegando à resistência. 149 testes automatizados passaram. Validar em simulação ao vivo os dois sentidos e a volta ao aviso comum após desaceleração. A validação do espaçamento também segue pendente.

**Região · mínimo de duas velas intermediárias.** Aplicado às horizontais por corpos do painel e unificado com o critério já usado em LTA/LTB. 148 testes automatizados passaram. Validar ao vivo três contatos com um e dois candles entre eles. Aguardar validação desta etapa. Respostas do usuário registradas em coleta e tendências. Próximas pendências incluem confirmação dos campos omitidos e correção do sentido do motivo de muitos toques.

**Primeira revisão dos 41 prints avaliados.** Há 37 avaliações completas e quatro parciais. As três correções de Tendência foram para TRANSIÇÃO. Aguardando esclarecer espaçamento, rompimentos, motivos e campos omitidos antes de alterar critérios. Ver docs/aulas/coleta.md.

**Galeria de avaliações.** Maximização do Windows liberada e tela cheia com F11 ou botão. Esc restaura. 146 testes passaram, incluindo preservação da avaliação e do ponto. Validar visualmente com um print real ao maximizar e restaurar.

**Confirmação em Prints de testes.** Salvar sem escolher classes confirma o painel. Seleção parcial mantém os demais campos sem avaliação. 145 testes automatizados passaram. Validar com um print em branco e conferir as classes ao voltar. Sem ajuste automático da estratégia.

**Treinamento · Prints de testes.** Galeria com avaliações independentes de Gráfico, Tendência e Região, motivos, observações, ponto opcional e resumo. Leitura do painel recuperada em 41/41 PNG de quatro sessões. 142 testes passaram. Próximo passo é o usuário avaliar alguns exemplos, reabrir e validar os motivos e o resumo antes de ajustar critérios. Sem alteração da estratégia. Ver docs/aulas/coleta.md.

**Janelas independentes da IQ Option.** Escolher janela → Analisar → Outra janela. Captura por identificador do Windows com windows-capture 2.0.1, mantendo a alternativa MSS por monitor. Teste ao vivo curto em duas janelas identificou 56 e 78 candles e marcador M1 em ambas. 140 testes passaram. Validar desempenho prolongado, virada M1 e testes simultâneos. Ver docs/aulas/coleta.md.

**TESTES · intervalo entre prints.** Substitui a espera inicial. Primeiro print imediato ao coincidir os filtros, próximo liberado pelo intervalo após a captura. Zero mantém um por ocorrência. 137 testes passaram com relógio simulado. Validar o contador em uso ao vivo. Ver docs/aulas/coleta.md.

**Região · confirmação no fechamento.** A prévia e os prints preservam suporte, resistência, LTA e LTB enquanto o mesmo M1 está em formação. 137 testes passaram. Validar ao vivo cruzamento e retorno, perda do marcador e reescala. Sem alterar os critérios de sinal.

**TESTES · filtros simultâneos.** Substituídos os relógios independentes por uma contagem conjunta opcional. Zero salva imediatamente uma vez por ocorrência. 133 testes passaram. Validar ao vivo BOM ou MÉDIO com ALTA e SUPORTE. Ver docs/aulas/coleta.md.

**Região · cautela implementada.** Aviso amarelo sob SUPORTE em BAIXA e RESISTÊNCIA em ALTA. Seleção e sinais preservados. 128 testes passaram. Validar a leitura do aviso ao vivo. RRC segue pausado.

**Região · referências aprovadas.** Exemplos 3 e 5 (cf6f97e6 e e0324824) validam pequenos suportes em alta. Usuário considera a direção ao avaliar a força. Próximo ponto é definir como pesar alinhamento e distância na seleção, mantendo RRC pausado. Ver notas de tendências.

**Região por corpos implementada no painel.** Três contatos com uma vela intermediária no mínimo, abertura e fechamento equivalentes. RRC pausado no painel. Os dois recortes anteriores perderam as três faixas antigas. 128 testes passaram. Validar a tolerância em exemplos positivos ao vivo antes de avançar. Sinais, classificação de Gráfico e Tendência preservados.

**Prioridade atual · suportes e resistências pelos corpos.** Pausar o estudo de RRC. Usuário exige limite recorrente nas bordas dos corpos. Ver revisão dos prints em docs/aulas/02-tendencias.md. Próximo teste é comparar o alinhamento das bases e dos topos dos corpos com as marcações anteriores. Critério registrado, detector ainda inalterado.

**Região em validação.** Painel identifica SUPORTE, RESISTÊNCIA, LTA, LTB ou RRC candidato e destaca o nível em azul-claro. Ver critérios nas notas de tendências. 126 testes passaram. Recorte f8f3b73a com posição atual estimada manualmente selecionou LTA. Validar ao vivo proximidade, empates e retornos de alta e baixa com o usuário. Sinal e execução permanecem sem alterações.

**Painel de Tendência.** ALTA e BAIXA em verde. Sem mudança nos critérios. Pendente validar ao vivo correções, inversões e conflitos entre diagonais e pivôs.

**Referência positiva de canal de alta.** Usuário aprovou as marcações no recorte f8f3b73a. Reprodução isolada BOM e ALTA, com duas LTAs e canal. Ver notas de tendências. Preservar esse caso em ajustes futuros e seguir com a validação ao vivo.

**Estabilidade de Gráfico e Tendência.** Painel com histerese e manutenção da diagonal ou leitura de pivôs. Em 98 exemplos por prefixos, trocas de nota 388 → 274 e de direção 325 → 293 com o mesmo filtro de qualidade. 121 testes passaram. Ver limites e método nas notas de tendências. Validar em simulação ao vivo a demora após inversão, rolagem e troca de ativo. Sem mudanças em sinais ou treinamento.

**Tendência após rompimento.** Pausa após quebra de LTA/LTB pode dar INDEFINIDA. No novo recorte a nota caiu para RUIM e bloqueou a tendência. 117 testes passaram. Validar em simulação ao vivo com nota MÉDIO ou BOM e observar a saída da pausa.

**Tendência · quatro recortes do usuário.** Implementados INDEFINIDA, TRANSIÇÃO e SEM DADOS. Reproduções com e sem exclusão da última detecção em vez da referência visual deram ALTA, BAIXA, TRANSIÇÃO, ALTA. Ver [notas](docs/aulas/02-tendencias.md). Validar em simulação ao vivo o reteste e as transições. Preservados veto de sinal M1, base e coleta.

**Autorização pontual · Gráfico e Tendência.** Implementados canais, força, organização e confluência interna nas últimas 60 velas fechadas. Tendência só após BOM ou MÉDIO. Região e Sinal são rótulos sem novas decisões. Sem alterações na coleta ou treinamento. Ver [critérios e comparação](docs/aulas/02-tendencias.md#painel-de-gráfico-e-tendência). 112 testes passaram. Próximo passo é validar ao vivo direção, canais e bloqueio ao mudar para RUIM. Não avançar às próximas etapas sem validação.

**Região de 5 toques / inversão · ajuste aplicado.** Segundo corte de corpo pelo centro invalida o nível, inclusive na inversão. Print reproduzido sem a faixa indevida, com o outro suporte preservado. 104 testes passaram. Nos 98 exemplos, concordância de 58 para 59 e RUIM liberados de 21 para 19. Validar ao vivo um rompimento isolado com pullback e o segundo corte. Ver [pauta](docs/aulas/pauta.md).

**Módulo 5 · aulas 5 e 6 registradas.** Dez aulas recebidas. [Notas](docs/aulas/02-tendencias.md) e [pauta](docs/aulas/pauta.md) cobrem o início, percurso e chegada no EUR/USD e a convergência de três referências no GBP/JPY. Sem mudanças no app ou na base. Aguardar próximas aulas ou indicação de fim do envio.

**Módulo 5 · aula 4.1 registrada.** Oito aulas recebidas. [Notas](docs/aulas/02-tendencias.md) e [pauta](docs/aulas/pauta.md) distinguem duas escalas de 50%, aproximação do suporte e retorno após ruptura no NZD/USD. Sem mudanças no app ou na base. Aguardar novas aulas ou indicação de fim do envio.

**Decisão do usuário · contexto local.** Com candles muito irregulares e um suporte, resistência, LTA ou LTB de excelente qualidade, classificar como MÉDIO e continuar a avaliação. Uma possível entrada nesse cenário exige candle-chave na própria região. RUIM continua bloqueado. Decisão registrada sem alteração no app.

**Análise da base com 98 exemplos.** Ver [coleta](docs/aulas/coleta.md). O classificador por regras concordou em 32 das 65 novas capturas. Priorizar a revisão humana dos três RUIM avaliados como BOM. Nenhum modelo treinado nem estratégia alterada.

**Validação do usuário · suporte inferior sob LTB.** Considera a linha inferior rompida mesmo após o retorno da vela verde. Registrado na pauta, sem alterar o app. A eventual inversão de função permanece em aberto.

**Diagnóstico de horizontais sob LTB.** Dois prints reproduzidos sem M1 ao vivo. Ver [pauta](docs/aulas/pauta.md). A diagonal não bloqueia horizontais. Diferenciar histórico de regiões e zonas ainda ativas. Sem mudança no aplicativo.

**Módulo 5 · aulas 3.1 e 4 registradas.** Sete aulas recebidas. Ver [notas](docs/aulas/02-tendencias.md) e [pauta](docs/aulas/pauta.md). CAD/JPY mostra uma operação assumida como contratendência e um suporte anterior ao recorte habitual. EUR/GBP distingue fechamento perto do canal de abertura seguinte afastada. Sem alterações no app ou treinamento. Aguardar próximas aulas ou aviso de fim do envio.

**Decisão vigente do usuário · aulas como referência.** Os critérios de gráfico, tendência, região e candle-chave ainda estão em definição. Por enquanto, registrar as aulas e usá-las para discutir o app atual e propostas futuras. Não incorporar ensinamentos ao código, à estratégia ou ao treinamento sem novo pedido explícito. A conclusão do envio das aulas permite a revisão conjunta, sem autorizar implementação automática. Consultar a [pauta por tópico](docs/aulas/pauta.md) e validar um tópico por vez.

**Módulo 5 · aulas 2 e 3 assistidas.** Tempos e exemplos em docs/aulas/02-tendencias.md. Retomada após correção no AUD/CAD e ruptura de linha curta dentro de baixa no EUR/AUD. Pendente diferenciar abertura e fechamento além da linha em reprodução. Sem mudanças na estratégia ou no treinamento. Aguardar próximas aulas ou indicação de fim do envio.

**Motivos opcionais.** 15 opções na coleta e na galeria, sem alterar a nota automática. 101 testes passaram e a seleção foi exercitada em janela de teste. Validar o fluxo em lote com o usuário. Comparação de modelos e ajustes matemáticos continuam para uma etapa futura.

**Importação em lote.** Treinamento permite selecionar vários prints e avançar automaticamente ao salvar ou pular. 101 testes passaram em base de teste. Validar um lote real. Motivos opcionais de classificação em discussão, ainda sem coleta.

**Treinamento → Meus gráficos.** Galeria com filtro, correção de nota e exclusão confirmada para lixeira local. 100 testes passaram. Navegação e alterações exercitadas em base temporária. Base real preservada com 27 exemplos. Próximo passo é validar a revisão no app.

**Base inicial salva e verificada.** 27 pares PNG e JSON com notas do usuário, 6 BOM, 9 MÉDIO e 12 RUIM. Continuar a coleta com sequências novas. Ver docs/aulas/coleta.md.

**Coleta para as duas IAs.** A tela Treinamento permite importar ou capturar, revisar o recorte congelado e salvar a nota humana junto com PNG e JSON. Ver [guia](docs/aulas/coleta.md). 99 testes passaram. Exercício temporário com 31 prints gerou 27 pares e recusou quatro por quantidade. Botões verificados com monitor simulado e importação. Próximo teste ao vivo pelo usuário, conferir recorte e contagens após reabrir. Aguardar validação antes de treinar modelos. Nenhuma alteração nas decisões da estratégia.

**EUR/USD OTC · 1,045985.** Corrigida a nota ausente sem referência M1. Reprodução do painel com captura simulada do print, 91 detecções, 90 usadas, RUIM e LTA rompida em cinza. Antes da queda, MÉDIO e LTA com quatro contatos. Sem M1 não avaliar sinais. 94 testes passaram. Próximo teste em simulação ao vivo com e sem painel lateral, verificando a nota e o término da linha. Aguardar validação.

**Retomada · validar marcações ao vivo.** Filtro de cortes horizontais e ajuste de LTA/LTB implementados. No recorte sem marcações de 0,053155 restou a resistência superior. No novo recorte de alta, 47 fechados, quatro contatos e MÉDIO com e sem a diagonal azul. Estrutura de pivôs M1 permanece independente. 92 testes passaram, 24/27 notas corretas nos 31 recortes, quatro sem nota. Conferir a projeção nos últimos corpos e o desaparecimento de horizontais cortadas em simulação. Aguardar validação do usuário.

**Tópico 2 · LTA e LTB implementadas na prévia e na qualidade.** O usuário autorizou considerar diagonais claras para MÉDIO ou BOM. Ver [critérios e resultados](docs/aulas/02-tendencias.md). LTA azul, LTB rosa, pontos de contato. A diagonal não substitui o veto de direção M1. 89 testes passaram. Nos 31 prints de calibração, 24/27 contra 23/27, quatro sem nota. Nos cinco recortes de alta houve LTA, mas a segunda linha curta do último ainda não foi confirmada. Conferir ao vivo com M1, especialmente linhas simultâneas, tolerância do corpo e perda da referência. Não avançar de tópico sem validação.

**Tópico 2 · Respeito à LTA confirmado pelo usuário.** Se o pavio inferior atravessa a linha e o corpo inteiro permanece acima, a LTA continua respeitada. Se a vela forma um martelo, o usuário reconhece um possível sinal a estudar no tópico 4. Ver exemplo da LTA curta nas notas do módulo 5. Sem mudança no script.

**Tópico 2 · Quatro recortes com possíveis LTAs.** Testados separadamente, os prints 1 e 2 deram RUIM e alta, 3 e 4 deram MÉDIO e alta. Ver notas do módulo 5. O usuário levantou a possibilidade de considerar diagonais respeitadas na qualidade do gráfico. Sem alteração de regras.

**Diagnóstico pontual EUR/USD M1.** Print recortado sem painel ACIMA, 59 detecções, mediana 14 px. Sem área automática, sem nota. Com a posição visual da vela ativa, 58 fechadas dão MÉDIO, com e sem volume. O contador M1 ao lado do ponto não está visível. Em teste com margem simulada de 76 px, localizar_preco apontou x≈1040 no recorte em vez de 1098, levando a RUIM. Falta captura integral para confirmar a causa ao vivo. Nenhuma regra alterada.

**Decisão para o tópico 4 · Sinal.** Em lateralização confirmada, o usuário quer futuramente avaliar tanto CALL quanto PUT em simulação. O candle-chave de confirmação deverá indicar se há entrada. Distinguir lateralização de estrutura indefinida ou dados insuficientes. Até definir e implementar essa confirmação, manter WAIT na lateralização. Preservar o veto contra tendência M1 definida.

**Escopo do tópico 2 definido pelo usuário.** Focar a movimentação terciária observada no M1. Dispensar a classificação automática em primária, secundária e terciária. O último M15 fechado pode contextualizar o movimento maior. Uma vela isolada informa a direção daquele intervalo, sem confirmar tendência maior. Nenhum novo filtro M15 foi definido.

**Tópico 2 · Tendência.** O usuário iniciou o tema com as aulas 1.1, 1.1.2 e 1.1.3 do módulo 5. [Notas com tempos e comparação com o programa](docs/aulas/02-tendencias.md). Priorizar a leitura da terciária e distinguir quebra de canal, lateralização e rompimento da faixa. O professor discute operações nos dois sentidos dentro da faixa. Permanece o veto do usuário contra M1. Sem alterações no script. Aguardar os próximos exemplos ou aulas e o aviso de fim do envio para revisão integral. Validação independente do tópico 1 continua pendente.

**Tópico 1 · Classificador ajustado e [comparado nos 31 prints](docs/aulas/comparacao-31-prints.md).** O usuário autorizou os ajustes. 23/27 notas corretas contra 11/27, 4 sem nota. A2 e A7 ainda passam como MÉDIO, C2 e C8 ficam RUIM (regressão em C8). 85 testes passaram. A amostra foi usada na calibração. Próxima validação com prints inéditos e captura direta. Aguardar validação antes do tópico 2.

### Diagnóstico anterior aos ajustes

**Tópico 1 · [Comparação dos 31 prints](docs/aulas/comparacao-31-prints.md).** Detector e classificador testados nos recortes, excluindo a última detecção por hipótese. Sem referência M1 automática. 11 acertos em 27 notas, 4 sem nota, nenhum BOM. Sete RUIM liberados e quatro gráficos aceitáveis bloqueados pelo critério de nota. Revisar com o usuário o peso dos pavios e a distinção entre faixa candidata e região respeitada antes de alterar o classificador.

**Tópico 1 · Recuperação implementada.** A partir da última mudança brusca, 0–9 velas M1 fechadas posteriores mantêm RUIM, 10–19 permitem até MÉDIO e 20 ou mais liberam a nota normal. A qualidade das últimas 30 continua obrigatória. Novo evento reinicia o prazo. 81 testes passaram. A contagem depende das colunas visíveis. Validar com gravação e ao vivo, inclusive sob mudança de zoom. Aguardar validação antes do tópico 2.

**Tópico 1 · Interpretação confirmada pelo usuário.** RUIM quando é difícil compreender onde o preço pode reagir. MÉDIO quando o gráfico é legível, mas exige maior seleção das regiões. BOM quando há regiões claras e respeitadas, mesmo com alguma irregularidade. MÉDIO também pode representar uma transição gradual em ambos os sentidos, conforme as regiões perdem ou ganham clareza. O usuário sugeriu excesso de pavios como possível motivo nos prints 4 e 8 da terceira série. Sem regra obrigatória de transição ou duração definida. Aguardar autorização antes de alterar o script.

**Tópico 1 · Terceira série.** O usuário classificou os nove prints como MÉDIO. Total de 31 prints, sendo 14 RUIM, 9 MÉDIO e 8 BOM. Confirmar o que limita a nota nos exemplos 4 e 7, especialmente o peso do trecho recente e a reação nos níveis após rompimento. Hipóteses nas notas do módulo. Manter o script intacto até autorização.

**Tópico 1 · Critério confirmado pelo usuário.** Suportes e resistências claros e respeitados permitem aceitar maior irregularidade nos tamanhos dos candles e nos pavios. Um candle de sinal na formação da região reforça essa leitura, sem ser obrigatório. Essa observação descreve a avaliação visual do usuário. Ainda não há autorização para alterar a pontuação do script.

**Tópico 1 · Segunda série comparada visualmente, sem alterar o script.** O usuário classificou os prints 1, 2 e 4 a 9 como BOM e o 3 como RUIM. Com a série anterior, são 8 prints BOM e 14 RUIM. Confirmar com ele as diferenças entre 3 e 7 da nova série, especialmente como distingue uma região respeitada de uma região apenas visitada várias vezes. Ver hipóteses nas notas do módulo. Aguardar validação antes de ajustar.

**Tópico 1 · Entender os critérios antes de alterar o script.** O usuário enviou 13 exemplos RUIM. Nos exemplos 2, 4 e 7, mesmo com tendência, destacou tamanhos irregulares, muitos pavios, suportes e resistências pouco claros e pouco respeito aos níveis. Também observou ausência de candles-chave. Para ele, candle-chave é um padrão que sinaliza uma possível entrada, como o martelo. Inicialmente pediu deixar esse critério fora do classificador. A avaliação do sinal de entrada fica no tópico 4. Aguardar novos exemplos antes de ajustar a classificação.

**Gráfico na lateral direita de Ver marcações.** Pelo exemplo do usuário, BOM (verde) e MÉDIO (amarelo) liberam a avaliação de tendência. RUIM (vermelho) ou — (sem referência ou dados) suspendem pivôs, zonas, tendência e sinais, preservando captura, marcações dos candles e registro M1. A classificação é reavaliada automaticamente. O aviso de zoom é independente. Não avançar para o tópico 2 sem validação.

Os limites iniciais em analysis/grafico.py são hipóteses do assistente, detalhadas nas notas do módulo. Em quatro quadros do mesmo vídeo todos foram RUIM, inclusive com 13 px. 77 testes passaram. Ainda não há validação da classificação pelo usuário nem em captura ao vivo.

**Interface atual, por decisão do usuário.** Após escolher o monitor, manter apenas o aviso de zoom, Ver marcações e Parar. Preservar as marcações na prévia, F11, duplo clique e Esc. Zoom adequado de 12 a 13 px inclusive, aviso para aumentar ou reduzir fora da faixa, sem bloquear. Os cálculos internos e o histórico M1 em memória continuam. Foram retirados da interface o Histórico, preços, relógio, contagens, resumos, mensagens de sinal e preço sob o cursor. As instruções antigas para abrir o Histórico ou conferir preços no painel são registros de etapas anteriores. Não restaurar esses campos sem pedido.

74 testes passaram. Na reprodução de dois quadros, 8 px pediu aumento e 13 px foi adequado. Prévia gerada e encerrada nos dois casos. Validação ao vivo pendente.

**Prioridade atual — revisar a metodologia do usuário, começando pelo tópico 1, Gráfico.** O usuário quer entender como o Visual Trading avalia cada critério e se a leitura coincide com a dele. Trabalhar um tópico por vez, nesta ordem, e aguardar sua validação antes de avançar. Registrar uma pergunta não autoriza alterar a estratégia.

1. **Gráfico** — A estrutura geral permite enxergar suportes e resistências claros? Os candles têm tamanhos regulares e pouco pavio? Distinguir a qualidade do movimento da qualidade da captura. O aviso de zoom mede largura em pixels e não responde a essas perguntas.
2. **Tendência** — Há direção clara ou o preço está lateralizado, em disputa entre regiões?
3. **Regiões** — Onde estão os suportes e resistências? As reações mostram que o preço respeita cada região? Se houver rompimento, há possibilidade de pullback?
4. **Sinal** — Nas regiões marcadas previamente, qual padrão de candle sugere que o preço respeitará a região? Verificar em simulação com que frequência a próxima vela segue o movimento esperado, sem presumir garantia.

Para cada tópico, explicar o comportamento atual, confrontá-lo com exemplos do usuário e separar o que coincide, o que diverge e o que falta verificar. Usar apenas informações disponíveis no momento da análise. Preservar o veto contra a tendência M1. [Roteiro da revisão](docs/aulas/01-estrutura-e-ciclo.md#metodologia-do-usuário-para-avaliar-uma-entrada).

### Desafio técnico 01 · 1.6 parcialmente validado e 1.7 pendente

**Desafio 01, passo 1.6 — validar OHLC do último M15 fechado.** O usuário pediu avançar. No topo do Histórico, ainda com o gráfico em M1, conferir o quarto anterior reconstruído a partir de 15 colunas completas do mesmo quadro. Não exige 15 minutos de sessão. É uma leitura atualizada da imagem, não um registro persistente. Se faltar referência, escala ou bloco válido, o painel indica a limitação. Nos segundos 00 e 01 aguarda a atualização visual. Zonas e sinais preservados.

71 testes passaram. Na gravação, 9 de 21 amostras permitiram reconstruir o mesmo bloco 21:30–21:45. Aos 04:00 os quatro preços ficaram a menos de um pixel do M15 de referência. Aos 00:15 um pavio ficou 6 px mais curto perto da linha laranja. Ver roteiro. Próximo teste ao vivo com velas de 12–13 px, comparar mais de um quarto independente com o M15 da plataforma. Validações diretas anteriores pendentes. Aguardar o usuário antes do 1.7.

### Etapa 1.5

**Desafio 01, passo 1.5 — validar OHLC no Histórico M1.** O usuário pediu implementar OHLC e deixou o momento da compra para depois. O Histórico mostra estimativas de abertura, máxima, mínima e fechamento, com seis casas, para velas fechadas registradas na sessão. Usa a escala do próprio quadro de leitura, inclusive na recuperação. Sem escala ou com geometria inválida ou cortada, mantém o registro com —. Não altera sinais. 68 testes passaram. Em sete trechos da gravação, seis fechamentos antes e depois, todos os seis com OHLC na versão nova. Sem registro no trecho de 09:05. Ver roteiro para limites e exemplo.

Teste ao vivo em M1 com a IQ Option maximizada. Abrir Histórico, conferir uma alta e uma baixa com a plataforma e mudar o zoom após o registro para verificar que os preços anteriores ficam estáveis.

### Etapa 1.4

**1.4 · Último segundo.** O usuário acompanha a vela em formação para tentar entrar na seguinte. Em quatro viradas da gravação, HORA DE COMPRA 00:30 coincidiu com M1 00:00 já no segundo :00 do rodapé, antes do avanço visual da coluna. Em :59 a compra indicava 00:31. Tempos no roteiro. Só HORA ATUAL tem leitura automática. Não confundir virada visual com prazo de execução. Validar os três relógios ao vivo antes de decidir sobre qualquer simulação antecipada. Nenhuma regra alterada.

O painel indica local, IQ Option ou estimada. Comparar com HORA ATUAL no rodapé maximizado, mesmo fuso do Windows, e conferir duas viradas M1 e os horários no Histórico. O relógio não cria fechamentos.

63 testes automatizados passaram. Na reprodução de 10 s a 5 FPS com hora local simulada 7 s adiantada, o relógio sincronizou em 1,8 s. Não houve validação ao vivo. Método, limitações e próximo teste no roteiro.

### Etapa 1.3

Na prévia, passe o cursor sobre a grade e a linha laranja em Cardano OTC M1 e repita após alterar o zoom. Conferir o preço aproximado ou “Sem escala”. 59 testes passaram. Em 12 quadros adicionais da gravação, a diferença em relação à etiqueta lida ficou abaixo de um pixel. Limites e método no roteiro.

### Etapa 1.2

O painel mostra a leitura experimental da etiqueta laranja em formato X.XXXXXX ou — quando não reconhecida. Conferir trocas rápidas dos dígitos em destaque e zeros finais.

56 testes automatizados passaram. Na gravação de 30/12, 10 de 11 quadros separados da calibração tiveram leitura correta e um ficou sem leitura. Ver detalhes no roteiro. A referência abaixo de 53 testes é anterior ao 1.2.

### Teste pendente do 1.1

**Teste no Windows** — na raiz do projeto, execute `.\.venv\Scripts\python.exe main.py`. Deixe a IQ Option Desktop maximizada, em M1, sem indicadores, com velas verdes e vermelhas. Selecione o monitor, abra a prévia e use F11 ou duplo clique para tela cheia. Esc sai da tela cheia.

1. Comece com cerca de 60 velas visíveis e largura mediana de 12 a 13 px. O alvo inicial de 75 foi revisto após a última gravação. O painel ainda aceita 8 a 14 px como faixa recomendada.
2. Mantenha o zoom e a posição horizontal estáveis. Compare o gráfico com os contornos amarelos dos corpos, em especial os pequenos. Observe as viradas M1 e os registros únicos em Histórico. Os contornos amarelos sozinhos não validam a extensão dos pavios.
3. Para avaliar pavios, compare máximas e mínimas detectadas com a imagem, inclusive nas pontas da sequência. Confira mais de um quarto de hora completo do mesmo ativo. Separe falhas de detecção, deslocamentos automáticos e diferenças de escala. Se houver lacunas, reproduza o caso antes de ajustar o detector.

O usuário aceita padronizar o zoom e evitar arrastar o gráfico. A plataforma ainda pode alterar a escala sozinha. A suspensão automática por zoom inadequado é uma proposta. A orientação de zoom atual não garante calibração.

## Última referência verificada

- Repositório [messiasas/Visual-Trading](https://github.com/messiasas/Visual-Trading), branch `main`. Na criação deste registro, HEAD era `de76996`. Já havia mudanças locais em `vision/candle_detector.py`, `test_candle_detector.py` e `docs/aulas/desafios.md`. Confira o estado atual com Git.
- **53 testes passaram** com `.\.venv\Scripts\python.exe -m unittest discover`. Isso cobre comportamento do software, sem validar rentabilidade ou precisão ao vivo.
- Gravação local `Gravando 2026-12-30 215755.mp4` em Downloads, 10 min 12 s. O detector passou a procurar contornos irregulares em lacunas internas e a estender pavios finos dessaturados contíguos. Não preenche velas ausentes por interpolação.
- Em 52 quadros M1 amostrados, o bloco anterior passou na checagem de colunas em 15 antes e 18 depois. Com 13 px foram 11 de 14 nas duas versões. Com 6 px, zero de 11. São amostras repetidas do mesmo período, sem independência estatística.
- Em 04:00, o ajuste recuperou 24 px de pavio. Para 21:30–21:44, a comparação manual com o M15 em 08:00 indicou máxima aproximada de 0,1712 e mínima de 0,1560. Um bloco conferido. Detalhes e testes futuros no [roteiro de desafios](docs/aulas/desafios.md).

## Objetivo e funcionamento

Aplicativo Windows que observa a tela e interpreta candles para simular CALL, PUT ou WAIT. O usuário prefere mudanças pequenas e testáveis, explicações funcionais breves e um gráfico limpo. Não há envio automático de ordens nem modelo de IA treinado.

| Arquivo | Responsabilidade atual |
|---|---|
| `main.py`, `interface.py` | Interface Tkinter escura, monitor inteiro por padrão, borda, prévia, histórico e Parar. Captura a 5 FPS como alvo. `--terminal` abre o fluxo alternativo. |
| `capture/screen_capture.py` | Captura de monitores e regiões com MSS. |
| `vision/candle_detector.py` | NumPy e OpenCV para cores, corpos, pavios, contornos, duplicações e lacunas. |
| `vision/chart_tracker.py` | Localização do gráfico, ponto do preço, rastreamento da vela ativa e orientação de zoom. |
| `models/candle.py`, `models/identificacao.py` | Geometria em pixels, proporções, altura relativa à mediana de até 20 anteriores do mesmo quadro, IDs por sessão e horários. |
| `analysis/pivos.py` | Extremos locais e tendência M1. |
| `analysis/support_resistance.py`, `analysis/zones.py` | Faixas, reações, referência M15, virada M1, histórico e sinais simulados. |

Dependências em `requirements.txt`. No eixo vertical da tela, Y menor significa preço maior. As medidas normalizadas descrevem formato. Valores brutos de Y de quadros com escalas distintas não são diretamente comparáveis.

## Regras que devem ser preservadas

- Pelo menos 31 candles detectados. A vela em formação fica fora das confirmações. O histórico em memória guarda fechamentos confirmados da sessão e é limpo ao parar. A meta de limitar a 120 velas ainda não foi implementada.
- Topos e fundos usam duas velas fechadas de cada lado. A tendência compara dois topos e dois fundos alternados nas últimas 30 velas fechadas. O último pivô pode ter até 10 velas posteriores. Esses parâmetros são experimentais.
- **CALL** apenas na alta, em suporte prévio, com martelo invertido vermelho. **PUT** apenas na baixa, em resistência prévia, com martelo verde de pavio inferior longo. O pavio principal mede pelo menos duas vezes o corpo. A simulação ocorre na abertura seguinte. Recuperação tardia de fechamento só alimenta o histórico.
- **WAIT** quando faltar confirmação, houver conflito com a tendência, lateralização ou leitura insuficiente. Não inverter o sinal bloqueado.
- Zonas com pelo menos 11 velas na região e três toques de fechamento ou pavio separados por pelo menos duas velas intermediárias. Suporte verde e resistência vermelha. Até três zonas visíveis, no máximo duas por lado. Prioridade por reação, pivôs, tendência, proximidade e coincidência M15.
- Um fechamento além da margem suspende a zona. Dois consecutivos confirmam rompimento. Inversão exige 11 velas posteriores e três novos toques espaçados. O usuário decidiu manter essas regras enquanto trabalhamos na calibração.
- M15 é uma referência visual opcional do quarto anterior alinhado ao relógio da sessão. Exige 15 colunas completas no mesmo quadro. A etiqueta do preço atual, quando reconhecida, ajuda a conferir a escala. OHLC estimado fica no histórico M1. Ainda não há sincronização comprovada ao vivo ou reconhecimento automático do ativo.

## Roteiro e decisões

Fases 01 a 04 têm uma base funcional de captura, processamento, reconhecimento e estruturação. A Fase 05 já tem pivôs, tendência M1 e seleção de regiões. A prioridade atual voltou à confiabilidade dos dados. Não considerar toda a análise técnica concluída.

1. **Calibração** — 1.1 detecção em validação. Depois avaliar 1.2 preço atual, 1.3 conversão de coordenadas, 1.4 sincronização, 1.5 OHLC, 1.6 reconstrução M15 e 1.7 validação com outros ativos e zooms. Avaliar a necessidade de OCR antes de adicioná-lo.
2. Ciclos em tempo real.
3. Acumulação e distribuição.
4. Medidas de força e exaustão.
5. Conflitos entre períodos e sinais.
6. Eficácia em simulação com dados independentes, incluindo sinais bloqueados.

## Aulas e metodologia

[Notas das sete aulas do módulo 4](docs/aulas/01-estrutura-e-ciclo.md). Aulas 1 e 1.1 tratam de regiões, exaustão e rompimento, retração e continuidade. Aulas 1.1.2 e 1.2 distinguem ciclos locais de lateralização sem direção. A aula 2 mostra ondas em escalas diferentes. A aula 3 usa extremos M15 como contexto para M1. A aula 4 apresenta Wyckoff e pausas que podem anteceder continuação ou reversão.

O módulo continua em estudo. Registrar novas aulas com exemplos e tempos. A contagem de fases, o harami, o volume e a classificação de Wyckoff não são filtros implementados. As mudanças pontuais já autorizadas estão descritas acima. Aguardar o usuário concluir o envio antes da revisão integral.
