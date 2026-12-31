# Visual Trading · Desafios após as aulas

Avaliar um desafio por vez. Preservar o veto a sinais contra a tendência M1 e o limite de três regiões. Antes de mudar o comportamento, comparar a versão atual e uma alternativa simples nos mesmos trechos, sem antecipar candles. Registrar a decisão antes de iniciar o próximo ajuste.

| Ordem | Desafio | Como decidir |
|---|---|---|
| 1 | Coordenadas, horário e referência M15 | Conferir a leitura M1 e o alinhamento das colunas. Avaliar se o gráfico exige preços absolutos ou se a comparação na mesma imagem basta. |
| 2 | Ciclos em tempo real | Marcar manualmente trechos direcionais, laterais e indefinidos. Verificar onde os pivôs M1 atuais já dão a resposta esperada e medir atraso e mudanças indevidas de direção. |
| 3 | Acumulação ou distribuição | Comparar pausas semelhantes seguidas de continuação e reversão. Se só for possível distingui-las depois da saída, manter a faixa sem classificação durante a pausa. |
| 4 | Traduzir força e exaustão em medidas | Comparar as regiões atuais com as marcações manuais. Testar uma medida adicional por vez e contar regiões relevantes omitidas e marcações extras. |
| 5 | Informações conflitantes | Revisar casos de M1 em alta chegando à resistência M15 e o inverso. Conferir o motivo de WAIT e garantir que uma referência M15 nunca autorize uma entrada contrária ao M1. |
| 6 | Eficácia em simulação | Comparar sinais emitidos e bloqueados em gravações novas. Separar dados de ajuste e avaliação, contabilizar perdas, empates, retornos e casos sem leitura. |

## Primeiro diagnóstico · Em aberto

### Interface simplificada e revisão do zoom

O usuário pediu manter Ver marcações, orientação de zoom e Parar durante a avaliação. O Histórico e os indicadores numéricos das etapas abaixo saíram da interface. Permanecem os cálculos e o histórico interno. A faixa recomendada passou de 8–14 para 12–13 px de largura mediana, com aviso sem suspensão. Na gravação 215755, 00:15 (8 px) passou de recomendado a aumentar e 04:00 (13 px) permaneceu adequado. Prévia renderizada e encerrada em ambos os casos. 74 testes passaram. Falta conferir ao vivo. O zoom não classifica a qualidade do movimento. Aguardar exemplos do usuário de gráficos bons e confusos.

### 1.6 · OHLC do último M15 fechado

O cabeçalho do Histórico mostra uma estimativa atualizada sem exigir 15 minutos de monitoramento. Reutiliza as 15 colunas M1 do quarto anterior já usadas nos extremos das zonas. Em 21:51 usa as velas de 21:30 a 21:44, com fim exclusivo às 21:45. Toma a primeira abertura, a maior máxima, a menor mínima e o último fechamento. Não combina quadros, não interpola lacunas e não mantém valor antigo quando a leitura falha. A espera experimental nos segundos 00 e 01 protege o resumo do atraso visual observado no 1.4. A seleção das zonas permanece igual.

Gravação 215755, Cardano OTC, 30/12. Comparação do bloco 21:30–21:45 com a vela anterior visível em M15. Cada quadro foi calibrado de forma independente. O M15 posterior serviu apenas para conferência.

| Fonte | Abertura | Máxima | Mínima | Fechamento |
|---|---:|---:|---:|---:|
| M1 em 04:00, 13 px | 0,167963 | 0,171187 | 0,155962 | 0,163127 |
| M15 em 08:00, 58 px | 0,168046 | 0,171264 | 0,155977 | 0,163103 |

Maior diferença absoluta de 0,000083, abaixo de 1 px do gráfico M15 (0,000115). Referência também estimada por imagem. Amostragem M1 de 00:15 a 07:15 a cada 30 s, mais 04:00 e de 09:00 a 10:00 a cada 15 s. Duas capturas separadas por 0,2 s para rastrear a vela ativa. Em 9 de 21 amostras havia bloco completo e OHLC. Todas representam o mesmo quarto. Em 00:15 e 01:45, largura 8 px e mesma escala, o mesmo pavio junto à linha laranja terminou em Y=465 e 471, com mínimas de 0,156500 e 0,156010. A presença de 15 colunas não garante pavios completos.

71 testes automatizados passaram, incluindo limites temporais, meia-noite, falhas nas pontas, duplicações e recorte. Janela do Histórico testada com dados da gravação. Pendente conferir ao vivo dois ou mais quartos independentes, com 12–13 px em M1. Anotar os preços antes de comparar com a plataforma em M15. Não misturar períodos ou ativos no histórico da sessão.

### 1.5 · OHLC M1 em validação

O Histórico da sessão preserva as medidas em pixels e proporções e agora mostra quatro preços estimados. Na alta, a abertura vem da base do corpo e o fechamento do topo. Na baixa, a ordem se inverte. Máxima e mínima usam os extremos da vela, incluindo pavios. Os limites em pixels são inclusivos. A escala é do quadro em que o fechamento foi observado, inclusive nas recuperações tardias. Sem escala, com corpo fora da vela ou com extremos tocando a borda vertical do recorte, ficam quatro traços. Não há preenchimento posterior nem uso do preço da nova vela. As seis casas exibidas são formatação. A precisão depende da escala e da detecção.

Comparação antes e depois na gravação 215755, a 5 FPS em trechos independentes de execução, iniciados 1 s antes de 00:05, 01:05, 02:05, 04:05, 05:05, 06:05 e 09:05, com até 16 amostras por trecho. Usamos o horário lido do rodapé. As duas versões registraram os mesmos seis fechamentos nos mesmos quadros, sem sinal nessas viradas. Nenhum registro no trecho de 09:05 em ambas. Os seis receberam OHLC na nova versão. Exemplo de 21:49–21:50, alta, O 0,155519, H 0,157155, L 0,154047 e C 0,156500. Sem referência numérica externa para aferir o erro.

68 testes automatizados passaram. Conferida também a tabela Tk com dados sintéticos com e sem escala. Validação ao vivo pendente. Comparar alta e baixa com valores da plataforma no mesmo ativo e minuto, registrar diferenças e conferir se o zoom posterior preserva o histórico. O usuário deixou o momento da compra para outra etapa. Sem mudança de estratégia ou reconstrução M15.

### 1.4 · Relógio em validação

**HORA DE COMPRA e último segundo.** O usuário relatou que acompanha a vela ainda em formação até o último segundo para tentar entrar na seguinte. Em 30/12, gravação 215755 a 30 FPS, foram conferidas quatro viradas M1 (21:48, 21:49, 21:50 e 21:52). Tempos relativos ao início do vídeo, em segundos. Cada coluna registra a primeira imagem observada do evento.

| Virada | Rodapé em :59 e compra 00:31 | Rodapé em :00 e compra 00:30 | Contador M1 em 00:00 | Contador em 00:59 e marcador na nova coluna |
|---|---:|---:|---:|---:|
| 21:48 | 3,733 | 4,700 | 4,867 | 5,833 |
| 21:49 | 63,700 | 64,733 | 64,867 | 65,900 |
| 21:50 | 123,700 | 124,733 | 124,833 | 125,800 |
| 21:52 | 243,700 | 244,733 | 244,833 | 245,867 |

O par M1 00:00 e compra 00:30 permaneceu visível por cerca de 0,87–0,90 s. O contador M1 zerou 0,10–0,17 s após a mudança do rodapé. Em 00:35 do vídeo, às 21:48:30, compra zerou com M1 em 00:30 e no segundo seguinte passou a 00:59. O deslocamento observado vale para essa configuração. A captura a 5 FPS pode perder transições curtas. Não foram medidos aceitação de ordem, latência de execução nem prazo efetivo da corretora.

Hipótese para futura simulação, sujeita à decisão do usuário. Comparar a vela provisória em compra 00:31 e no primeiro quadro do par 00:30/00:00, registrando apenas o que já estava visível. Conferir depois se a forma se manteve. O programa ainda lê apenas HORA ATUAL e exige virada visual para o sinal. Sem mudança de estratégia ou execução.

Por pedido do usuário avançamos antes da validação direta do 1.3. Antes só a hora local datava a captura. Agora vision/relogio.py lê HH:MM:SS de HORA ATUAL no rodapé, sem usar o contador de compra. Após dois avanços coerentes, o painel indica IQ Option e a referência alimenta M1 e M15. Até lá usa hora local. Se perder a referência após sincronizar, indica hora estimada pelo tempo monotônico desde a última sincronização, sem prazo máximo até parar ou recuperar a leitura. A data é a mais próxima da local, supondo o mesmo fuso. Não há leitura da data nem do fuso da plataforma. A primeira sincronização pode corrigir a abertura inicial antes da primeira virada. Preservados o histórico, a confirmação visual e o veto contra a tendência M1.

Máscaras dos segundos 00 a 09 em 04:05–04:14 da gravação 215755. Nos 10 segundos iniciais, a 5 FPS, simulamos hora local 7 s adiantada. A sincronização ocorreu em 1,8 s e acompanhou 21:47:59 → 21:48:00 em 4,8 s de vídeo. Foram 9 quadros locais e 41 sincronizados. Teste do relógio em reprodução, sem comprovar o fechamento visual. 63 testes automatizados passaram, incluindo meia-noite, perda de referência, retomada e preservação da abertura após virada.

Próximo teste em M1 maximizado com o mesmo fuso no Windows e na plataforma. Conferir duas viradas e um limite de quarto de hora. Comparar rodapé, painel e Histórico. Anotar períodos em local ou estimada e eventuais divergências. OCR calibrado para o rodapé da gravação 1916 × 1078, sensível a escala, fonte e layout.

### 1.3 · Conversão vertical em validação

Por pedido do usuário, avançamos com 1.1 e 1.2 pendentes de validação direta. Antes só havia o valor da etiqueta. Agora, ao passar o cursor na prévia, vision/escala.py estima o preço pela altura na imagem original. A grade varia entre passos de 0,01 e 0,02 nos exemplos. A escala linear é recalculada no quadro atual com ao menos três rótulos X.XX coerentes e maioria estrita. Se houver preço lido, a linha laranja deve concordar em até dois pixels. Sem etiqueta legível, usa apenas a grade. A implementação é experimental e depende do contraste e das dimensões do painel da gravação 1916 × 1078. Não alimenta OHLC nem sinais.

Na gravação 215755, em 12 quadros de 00:22 a 09:32 a cada 50 s, o eixo foi aceito nos 12. No pixel de maior intensidade de vermelho da coluna 1650 na área do gráfico, a diferença absoluta para a etiqueta lida pelo 1.2 foi de até 0,75 px (arredondada). É comparação interna na mesma gravação, sem cotação externa. 59 testes passaram, incluindo variação de escala, eixo invertido, referência divergente e perda da grade.

Próximo teste ao vivo em Cardano OTC M1 maximizado. Conferir cursor sobre três linhas de grade e sobre a linha laranja em tela cheia, antes e depois de mudar o zoom. Registrar desvios, resolução, escala do Windows e ocorrências de “Sem escala”.

### 1.2 · Preço atual em validação

O usuário pediu avançar com a validação ao vivo do 1.1 pendente. Antes, o rastreador localizava o ponto em pixels sem ler o número. Agora o painel também compara os algarismos da etiqueta laranja com máscaras binárias, sem nova dependência. O resultado não alimenta os sinais nem converte outras coordenadas em preços.

Na gravação 215755 do Cardano OTC, usamos 30 amostras de 00:00 a 07:15 para obter as máscaras. Em outros 11 quadros completos de 07:30 a 10:00, também a cada 15 segundos, 10 valores coincidiram com a leitura manual e 09:30 ficou sem leitura. A amostra inclui a troca de período e pertence à mesma gravação. Não demonstra precisão em outros ativos ou escalas. Os modelos pequenos ainda não incluem 3 e 9.

56 testes automatizados passaram, incluindo casos sintéticos de zeros finais, etiqueta ausente e texto incompleto. Próximo teste em captura direta com IQ Option maximizada, M1 e etiqueta X.XXXXXX. Comparar preço e painel no mesmo quadro. Anotar valores divergentes e ocorrências de — separadamente.

### Gravação de 30/12/2026 · 215755

52 quadros M1 amostrados a cada 10 segundos, excluindo o trecho M15. Comparação das mesmas imagens antes e depois de recuperar contornos nas lacunas e prolongar pavios dessaturados contíguos. Blocos aceitos pela checagem de colunas:

| Largura mediana | Antes | Depois |
|---|---|---|
| 6 px | 0/11 | 0/11 |
| 8 px | 2/20 | 3/20 |
| 10 px | 2/7 | 4/7 |
| 13 px | 11/14 | 11/14 |

Às 21:51:55 (04:00), o bloco 21:30–21:44 tinha máxima detectada em Y=316, corrigida para 292, e mínima em 547. No M15 às 21:55:55 (08:00), os extremos da vela anterior estavam em 324 e 457. Pelas grades de cada imagem, os pares correspondem aproximadamente a 0,1712 e 0,1560. Conferência manual de um bloco, sem OCR. A contagem de blocos disponíveis não mede precisão. O arquivo comprimido pode introduzir perda de cor ausente na captura direta.

Próximo teste: validar mais quartos independentes em captura direta com corpos de 12–13 px e investigar colunas ausentes nas pontas. Não alterar a estratégia de simulação.

### Gravação anterior

Na reprodução anterior, o bloco M15 passou na checagem de colunas em 7 de 160 amostras com pelo menos 30 velas fechadas. As amostras incluem imagens do mesmo quarto de hora. Essa contagem mede disponibilidade, não precisão nem quantidade de regiões M15.

1. Escolher um trecho M1 com horário visível. Conferir manualmente os 15 candles do quarto anterior, o primeiro e último minuto e os dois extremos.
2. Comparar com o detector. Separar vela ausente, coluna deslocada, horário incorreto e histórico fora da tela. Repetir em outro zoom.
3. Se faltar uma vela, preservar a ausência de referência. Se a falha for visual, corrigir a detecção antes de avaliar OCR. Considerar calibração de preços quando for necessário reunir dados de escalas diferentes.
4. Registrar trecho, resultado antes e depois, efeito na prévia e decisão de manter, ajustar, adiar ou descartar. Não alterar o filtro de sinais durante este diagnóstico.
