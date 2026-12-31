# Visual Trading · Contexto para continuar o projeto

## Ponto de retomada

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
