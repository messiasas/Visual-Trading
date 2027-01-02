# Coleta de gráficos

## Escolha congelada

Em resultado_opencv/pavios_fechados, os cinco pontos e tempos originais foram preservados sobre os candles históricos completos. 01, 03 e 04 terminaram em pavios, 02 acima da máxima e 05 dentro do corpo. Os segundos vieram de trajetórias artificiais. A amplitude histórica não confirma o momento da passagem.

Testes registra direção, modalidade, região, fluxo e horário quando a entrada satisfaz os filtros. A prévia segue imediata. O arquivo espera a confirmação do mesmo identificador M1 e usa o quadro de fechamento com a legenda da decisão original. A elipse inclui máxima e mínima da vela escolhida. Em pavio, o ponto permanece no preço da entrada, ajustado à escala final. O intervalo conta da escolha. Capturas sem entrada seguem imediatas. Desativação, interrupção ou ausência de confirmação após 65 s descartam a pendência para não fotografar outra vela.

As cinco aberturas históricas foram refeitas em resultado_opencv/aberturas_fechadas com a mesma escolha e o candle final original. No exemplo 01, o usuário reconhece resistência anterior convertida em suporte e candle vendedor antes da compra. Registrar como referência de RRC para revisão futura. A leitura automática continua SUPORTE, com RRC pausado. O fechamento positivo é desfecho, não condição da escolha.

178 testes passaram incluindo fechamento contrário, identificação de coluna, mudança de escala e cancelamento. Validar ao vivo que o contador avança só depois da virada e a próxima vela não recebe a marca da anterior.

## Simulação de abertura e pavio

RRC horizontal e diagonal pausados no painel e em Testes. Na seleção, deixar Candle-chave vazio e marcar COMPRA e VENDA. Em Região e fluxo, filtrar Modalidade por Abertura ou Pavio. Intervalo zero registra por ocorrência. Os padrões continuam descritivos, sem autorizar entrada. A marca ciano é a simulação, a cruz cinza apenas acompanha o preço.

- Abertura exige virada visual confirmada, primeiros dois segundos e fechamento anterior e preço de abertura junto à referência projetada em cada coluna. A elipse acompanha a vela. Pavio registra um ponto fixo no primeiro preço observado próximo ou além do limite externo antes de 29,000 s no relógio M1. Não exige recuo antecipado. O preço marcado usa a escala do gráfico e é reprojetado se a escala mudar.
- Exigir gráfico liberado, tendência e pivôs concordantes e Pouco fluxo ou Exaustão. Uma marca por minuto por painel. Hipótese inicial para o limite externo é a mediana de pelo menos dois excessos de pavios anteriores com corpo junto à região. A força é a das velas fechadas. Não se mede volume. Não há execução de ordens nem avaliação de ganho.
- 176 testes passaram. Em resultado_opencv/entradas_29s há cinco aberturas reconstruídas de imagens históricas e cinco trajetórias de teste de dois pixels por segundo sobre históricos reais. Os horários de pavio são simulados. Não contar como validação temporal. Na coleta passiva o marcador não foi confirmado na borda direita. A amostragem de gravações não forneceu cinco casos temporais. Repetir com ponto luminoso visível e espaço à direita, verificando direção, posição e tempo.

Em Testes, **Selecionar todos** marca todas as opções da aba aberta, inclusive Entrada na primeira aba. **Limpar aba** desmarca somente essa aba. **Limpar filtros** desmarca as três abas.

Nos novos prints de Testes, a moldura lilás com o nome do padrão identifica as velas fechadas a avaliar. A vela M1 em andamento fica fora. Sem padrão ou sem leitura de Candle, a moldura é omitida. Prints antigos permanecem inalterados.

## Desempenho na virada do M1

Cada janela pede imagens ao Windows com intervalo mínimo de 120 ms. A análise usa o instante da captura. Para confirmar o salto do marcador em duas imagens, pode consultar a amostra intermediária inédita de mesma resolução, até 400 ms antes do quadro atual. A confirmação continua exigindo o mesmo gráfico, largura compatível e intervalo de até 1,5 s. A detecção reutiliza as cores já convertidas e limita a busca do marcador à faixa de preço e à linha encontrada.

Com várias janelas, a prévia é redesenhada no máximo a cada 0,9 s em condições normais. Do segundo 59 até o fim do segundo 2, o app prioriza a análise e suspende redesenhos de rotina. Uma virada ou mudança de Entrada atualiza a prévia imediatamente. Os filtros e prints continuam sendo avaliados independentemente do desenho.

As duas rodadas intermediárias registraram 7 de 8 viradas cada. Na primeira também havia testes automatizados em execução. Após os ajustes finais, em 125 s com quatro prévias de janelas de 1920 × 1080, a mediana por janela ficou entre 0,504 e 0,509 s, com máximo de 1,368 s entre análises. Nas duas viradas consecutivas os intervalos entre marcadores confirmados ficaram entre 0,367 e 0,871 s. Cada gráfico registrou ambas as viradas uma única vez. Seis velas fechadas estavam disponíveis na primeira leitura da virada e duas na seguinte. A recuperação tardia só alimenta o histórico. O teste mediu captura e reconhecimento, sem garantir que toda entrada elegível seja identificada. Repetir com gravação de prints de Testes ativa.

## Testes de Entrada e treino local

Em Testes → Seleção do print, combine Gráfico, Tendência, Região, Candle-chave e Entrada opcional. Candle-chave é o padrão fechado antes da possível entrada. Por exemplo, BOM + ALTA + SUPORTE + Martelo registra o conjunto mesmo com AGUARDAR. Marcar também COMPRA exige que essa direção esteja indicada. O atalho Só entradas foi removido porque substituía as escolhas anteriores.

Detalhes do candle e Região e fluxo acrescentam condições à mesma seleção. Em cada coluna, basta uma opção marcada coincidir. Colunas vazias não restringem a captura. Limpar filtros limpa todas as abas. Use Iniciar nova sessão com intervalo zero para registrar uma vez por ocorrência. O limite continua em 30 prints por sessão.

Os novos PNGs incluem as medidas e o estado do painel. Na avaliação, revise também Candle. Treinar IA recalcula sugestões por categoria a partir das classes salvas, sem usar justificativas como pesos ou enviar ordens. São necessários 20 vetores distintos por categoria e pelo menos duas classes com três exemplos cada. Prints antigos sem medidas permanecem disponíveis para revisão manual.

Primeiro treino de Gráfico com 99 exemplos. Comparação exploratória com os cinco vizinhos mais próximos, retirando o próprio exemplo e sequências com 16 cores consecutivas em comum. Coincidiram 53 de 99 notas, sendo 32 de 51 RUIM, 19 de 41 MÉDIO e 2 de 7 BOM. A base também orientou os ajustes, portanto falta validação independente. Coletar mais gráficos BOM e revisar novas amostras de Tendência, Região e Candle. A IA é apenas consultiva.

## Origem da captura

Na tela inicial, escolha um monitor ou **Escolher janela**. A lista identifica janelas do executável IQ Option.exe pelo número da janela no Windows. **Localizar** traz a instância para a frente. **Analisar** restaura a janela se preciso. Use **Outra janela** em qualquer painel da IQ Option para adicionar outra instância. **Ver painel** restaura o painel existente. Cada painel acompanha a aba exibida naquela janela e tem memória, prévia e configuração de TESTES próprias. Os prints de janela mostram seu identificador no rodapé.

Ao testar quatro gráficos, o terceiro pedido de prévia foi descartado porque o último quadro processado tinha mais de dois segundos. Agora Ver marcações aguarda o próximo quadro nesse caso. O agendamento também dá tempo para desenhar as janelas entre análises. No teste ao vivo após a correção, as quatro prévias abriram e exibiram os gráficos. A cadência com quatro janelas ainda precisa ser validada durante as viradas M1.

Janelas podem ficar sobrepostas. Manter as plataformas restauradas. Quando minimizadas ou sem imagens novas, a captura pausa. **Parar** interrompe apenas aquela análise. Fechar o painel principal encerra todas. A captura de janelas usa windows-capture, sem recorrer à tela inteira se a janela fechar. Teste ao vivo breve com duas instâncias confirmou captura simultânea, sem ordens. Falta avaliar desempenho prolongado.

## TESTES para revisão visual

**Esclarecimentos do usuário sobre o primeiro lote.** Campos omitidos em avaliações parciais significam concordância com o painel. Isso inclui quatro notas de Gráfico e uma de Tendência. O motivo “Direção antiga mantida demais” foi usado para indicar muitos toques respeitando a linha, uma avaliação positiva da região. Pendentes a adequação da galeria e a revisão desses registros conforme a interpretação confirmada.

**Primeiro lote avaliado pelo usuário (41 prints).** Coincidência de classes em 37/37 avaliações de Gráfico, 37/40 de Tendência e 39/41 de Região. Quatro prints ficaram sem nota de Gráfico e um deles também sem Tendência. TRANSIÇÃO em d5a2fb, b6e302 e 78de49. Região corrigida de LTB para SUPORTE em b6e302 e de SUPORTE para RESISTÊNCIA em 7ace8b. O usuário pediu maior espaçamento nos contatos horizontais e elogiou confluências em ba5d0f, efe3b5 e 7dfcd0. Confirmar contagem de velas intermediárias, aplicação às diagonais e interpretação das justificativas. Coincidência de classe pode incluir ressalvas sobre a força da região.

Em **Treinamento → Prints de testes**, maximize pela barra do Windows ou use **Tela cheia (F11)**. Esc sai da tela cheia. O print mantém a proporção e a marcação acompanha o redimensionamento.

**Treinamento → Prints de testes** percorre as sessões de prints_testes da mais recente à mais antiga. O usuário pediu avaliações independentes para Gráfico, Tendência e Região. Escolha a classe de um ou mais campos, abra Motivos e acrescente observações opcionais. Salvar sem selecionar nenhuma classe confirma as leituras disponíveis do painel, inclusive SEM REGIÃO quando o rodapé mostra região ausente. Motivos e notas são preservados. Sem leitura reconhecida, escolha manualmente. Se escolher ao menos uma classe, os demais campos não avaliados ficam fora da comparação. Próximo pula sem confirmar. SEM REGIÃO é uma avaliação explícita. Para indicar uma região, selecione o tipo e clique no nível. O botão direito limpa o ponto. Salvar e avançar registra o exemplo. Anterior permite revisar e corrigir.

A cópia do PNG completo e dados.json ficam em treinamento/avaliacoes por conteúdo, separados dos recortes de Meus gráficos. A cópia pode incluir informações pessoais. O ponto usa pixels da imagem original a partir do canto superior esquerdo. A leitura automática exige correspondência exata do rodapé padrão. Em caso de formato desconhecido a avaliação continua disponível sem comparação. Manter os originais em prints_testes para navegar. Resumo compara classes salvas e mostra até três motivos frequentes por campo nas divergências. A posição indicada não entra na contagem. Os motivos são hipóteses para investigar com o usuário, sem ajuste automático da estratégia.

Verificação em 41 PNG de quatro sessões recuperou 38 MÉDIO e 3 BOM do painel. Amostra filtrada, sem estimativa de acurácia. 142 testes automatizados passaram. Falta validar o fluxo com avaliações reais do usuário.

Marcar uma ou mais opções e escolher **Iniciar nova sessão**. Todas as colunas selecionadas devem coincidir simultaneamente. Dentro da mesma coluna, qualquer opção marcada serve. Colunas vazias são ignoradas.

**Intervalo entre prints** em minutos e segundos. A primeira combinação válida gera captura imediata. Após salvar, o intervalo impede novas capturas mesmo se os filtros deixarem de coincidir e voltarem. Quando o prazo acaba, a primeira leitura válida gera outro print e inicia novo intervalo. Zero ou vazio registra uma vez por ocorrência. Parar o monitor preserva o prazo, o total e os filtros. Uma nova sessão começa sem espera.

Cada PNG inclui o monitor com marcações, data, hora, classificações e filtros ativos. Limite global de 30 PNG por sessão. **Abrir prints** abre a pasta local `prints_testes`, separada do treinamento e ignorada pelo Git. Outros conteúdos visíveis no monitor podem aparecer. **Desativar** interrompe as capturas sem parar a análise. **Região → RRC** permite capturar e avaliar o reteste candidato após afastamento e oscilação. Para conferir casos descartados, usar um filtro mais amplo, como Gráfico BOM ou MÉDIO.

## Diagnóstico com 98 exemplos

Contagem de 7 BOM, 41 MÉDIO e 50 RUIM. Comparação por ordem de gravação, separando os 33 registros anteriores. Reaplicação de classificar_grafico aos candles_px das 65 novas capturas do monitor, sem usar motivos. Não mede desempenho de IA treinada nem reproduz a sessão ao vivo.

| Nota humana | App BOM | App MÉDIO | App RUIM |
|---|---:|---:|---:|
| BOM | 0 | 2 | 0 |
| MÉDIO | 3 | 16 | 9 |
| RUIM | 3 | 16 | 16 |

Dos 19 RUIM liberados, 17 não tinham motivos. Casos RUIM classificados como BOM sem motivos, identificados pelo começo da pasta, foram 4ece8b7b (sem a contribuição da LTA volta a RUIM), b9ea6633 e 535844dd (sem diagonal). Entre 16 MÉDIO com LTA ou LTB respeitada anotada, só três exibiam alguma diagonal detectada. Não há coordenadas humanas para confirmar correspondência. Os exemplos 90 e 91 em ordem cronológica compartilham 52 direções consecutivas com correlação de fechamento acima de 0,9999. Manter juntos na divisão de treino e teste.

Antes de dar a nota, abra Motivos, marque os critérios que influenciaram a decisão e clique em Aplicar. A nota salva o conjunto. Em Meus gráficos, Aplicar salva os motivos imediatamente, inclusive quando todos forem desmarcados. Trocar a nota preserva os motivos. O campo motivos contém códigos definidos em coleta.py. Ausência ou lista vazia significa que não houve anotação. Não assumir que um item desmarcado seja falso. Para avaliar modelos, usar esses dados como anotações humanas auxiliares, sem entregar a justificativa humana como entrada para prever a própria nota.

Use Importar prints e selecione vários arquivos com Ctrl ou Shift. A cada nota, o par é salvo e o próximo print aparece. Pular deixa o arquivo sem classificação. Repetidos e inválidos são ignorados e contabilizados no resumo. Uma falha de gravação mantém o exemplo na tela. Encerrar lote descarta a fila restante e preserva as notas salvas. A fila não é retomada ao fechar a janela.

Em **Meus gráficos**, use o filtro de nota e os botões Anterior e Próximo. Os mais recentes aparecem primeiro. Clique em outra nota para salvar a correção imediatamente. Com filtro ativo, o exemplo corrigido sai da lista daquela categoria. Excluir pede confirmação e move a pasta inteira para treinamento/lixeira. Para recuperar manualmente, mova a pasta para treinamento/graficos usando o campo id do JSON como nome, se ainda não existir. Voltar preserva uma captura que ainda aguarda classificação.

Importação inicial dos 31 prints de referência com as notas do usuário. Foram verificados 27 pares, incluindo B3 como RUIM. A3, A5, B5 e B6 ficaram fora por terem menos de 30 candles disponíveis.

Abra Treinamento para importar um print ou selecione o monitor e use Capturar gráfico. A imagem fica congelada enquanto o monitoramento continua. Confira se o recorte mostra a sequência desejada. Clique em BOM, MÉDIO ou RUIM para salvar. Para pular, carregue outro exemplo. Evite desenhos manuais, outros aplicativos sobre o gráfico e sequências quase idênticas.

## Dados locais

Cada pasta em treinamento/graficos contém grafico.png e dados.json. O nome identifica o conteúdo do PNG. Duplicatas exatas são recusadas. O app não adiciona suas marcações ao recorte, mas preserva o que já aparece na corretora. A nota humana fica em classe, com MEDIO sem acento. A nota automática não é incluída.

O mínimo de 30 vem da metodologia do usuário. O limite de 60 é uma escolha inicial para acompanhar a janela das diagonais. Com referência M1, a coluna em formação fica de fora. Em arquivos e sem referência, reserva-se a última detecção. A imagem e as métricas usam a mesma sequência detectada. Falhas do detector podem deixar velas visíveis sem registro individual.

Em candles_px, x cresce à direita e y para baixo, a partir do canto superior esquerdo do recorte. Caixa contém x, y, largura e altura. Preço só existe quando o eixo do monitor permite a conversão. Janelas resume 10, 30 e o total de candles usados. Estrutura, regiões e linhas são estimativas recalculadas no recorte, sem referência M15 e sem o filtro da nota automática. Capturado_em registra a hora local do monitor e fica nulo em importações.

Na futura avaliação, separar sequências relacionadas entre treino e teste. Não usar classe, nomes, identificadores ou horários como características do modelo. Os 31 exemplos usados na calibração do script não são teste independente.
