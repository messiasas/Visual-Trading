# Qualidade do gráfico · comparação das duas versões

**Rodada posterior com LTA e LTB.** Repetindo os mesmos 31 recortes e a exclusão da última detecção, apenas C2 mudou de RUIM para MÉDIO. A concordância passou de 23/27 para 24/27 (88,9%). Permanecem A2 e A7 liberados indevidamente e C8 bloqueado. Quatro sem nota. A tabela abaixo preserva a comparação anterior à inclusão das diagonais.

A, B e C seguem a ordem das três séries enviadas. B3 é RUIM. Os 31 recortes passaram pelo mesmo detector. Em ambos os testes excluímos a última detecção como possível vela em formação. O número de velas disponíveis foi conferido em cada imagem. Quatro ficaram abaixo do mínimo de 30. Sem avaliação da referência M1 ao vivo.

| Medida | Antes | Depois |
|---|---:|---:|
| Nota correta | 11/27 (40,7%) | 23/27 (85,2%) |
| Decisão correta de prosseguir ou bloquear | 16/27 (59,3%) | 23/27 (85,2%) |
| RUIM liberado | 7/12 | 2/12 |
| BOM ou MÉDIO bloqueado | 4/15 | 2/15 |
| Sem nota | 4/31 | 4/31 |

Os mesmos exemplos foram usados na calibração. Esses números não estimam o desempenho em imagens inéditas. A decisão de prosseguir significa avaliar tendência, sem implicar uma entrada.

## Resultados por imagem

| Print | Usuário | Anterior | Atual | Comparação |
|---|---|---|---|---|
| A1 | RUIM | MÉDIO | RUIM | Corrigido |
| A2 | RUIM | MÉDIO | MÉDIO | Erro mantido |
| A3 | RUIM | — | — | Sem nota |
| A4 | RUIM | MÉDIO | RUIM | Corrigido |
| A5 | RUIM | — | — | Sem nota |
| A6 | RUIM | RUIM | RUIM | Acerto mantido |
| A7 | RUIM | MÉDIO | MÉDIO | Erro mantido |
| A8 | RUIM | MÉDIO | RUIM | Corrigido |
| A9 | RUIM | RUIM | RUIM | Acerto mantido |
| A10 | RUIM | RUIM | RUIM | Acerto mantido |
| A11 | RUIM | RUIM | RUIM | Acerto mantido |
| A12 | RUIM | RUIM | RUIM | Acerto mantido |
| A13 | RUIM | MÉDIO | RUIM | Corrigido |
| B1 | BOM | MÉDIO | BOM | Corrigido |
| B2 | BOM | RUIM | BOM | Corrigido |
| B3 | RUIM | MÉDIO | RUIM | Corrigido |
| B4 | BOM | MÉDIO | BOM | Corrigido |
| B5 | BOM | — | — | Sem nota |
| B6 | BOM | — | — | Sem nota |
| B7 | BOM | MÉDIO | BOM | Corrigido |
| B8 | BOM | MÉDIO | BOM | Corrigido |
| B9 | BOM | MÉDIO | BOM | Corrigido |
| C1 | MÉDIO | RUIM | MÉDIO | Corrigido |
| C2 | MÉDIO | RUIM | RUIM | Erro mantido |
| C3 | MÉDIO | MÉDIO | MÉDIO | Acerto mantido |
| C4 | MÉDIO | MÉDIO | MÉDIO | Acerto mantido |
| C5 | MÉDIO | MÉDIO | MÉDIO | Acerto mantido |
| C6 | MÉDIO | MÉDIO | MÉDIO | Acerto mantido |
| C7 | MÉDIO | MÉDIO | MÉDIO | Acerto mantido |
| C8 | MÉDIO | MÉDIO | RUIM | Regressão |
| C9 | MÉDIO | RUIM | MÉDIO | Corrigido |

## Casos a revisar

- A2 e A7 ainda passam como MÉDIO. A2 tem duas reações próximas que o algoritmo aceita e alturas regulares. A7 tem uma reação forte em dois fundos. A variação dos corpos limita a nota a MÉDIO. Conferir com o usuário por que essas faixas são pouco claras.
- C2 permanece RUIM. Não houve par de reações que atendesse à nova regra e a regularidade não bastou para liberar.
- C8 caiu de MÉDIO para RUIM. A maior soma de cinco corpos foi cerca de 5,07 vezes a menor, acima do limite experimental de 4. O trecho de corpos curtos entre impulsos merece revisão com outros gráficos.
- A3, A5, B5 e B6 ficaram com 29, 26, 29 e 18 detecções após excluir a última, respectivamente.

## Versão anterior · registro original


A corresponde à primeira série, B à segunda e C à terceira. A numeração segue a ordem de envio. B3 foi classificado como RUIM pelo usuário.

Recortes sem área completa da plataforma. Usamos analisar_monitor e passamos as detecções exceto a última a classificar_grafico. O painel normal aguardaria referência M1. Não houve validação ao vivo. As contagens refletem o detector e podem incluir falhas de segmentação.

11 acertos em 27 notas (40,7%). Para a decisão de liberar ou bloquear a tendência, 16 em 27 (59,3%). Sete liberações indevidas e quatro bloqueios indevidos. Quatro recortes sem nota.

Regulares exige 21 de 30 alturas entre metade e uma vez e meia a mediana. Corpo exige 18 de 30 corpos ocupando pelo menos 60% da altura. Faixa indica alguma candidata. As três condições são necessárias para BOM. A1 teve 18 velas após a mudança brusca e A12 teve uma.

| Print | Usuário | Script | Resultado | Velas usadas antes do corte em 30 | Regulares | Corpo | Faixa |
|---|---|---|---|---:|---:|---:|---|
| A1 | RUIM | MÉDIO | Divergência | 36 | 24 | 14 | Sim |
| A2 | RUIM | MÉDIO | Divergência | 77 | 30 | 12 | Sim |
| A3 | RUIM | — | Sem nota | 29 | — | — | — |
| A4 | RUIM | MÉDIO | Divergência | 59 | 25 | 13 | Sim |
| A5 | RUIM | — | Sem nota | 26 | — | — | — |
| A6 | RUIM | RUIM | Acerto | 107 | 25 | 14 | Não |
| A7 | RUIM | MÉDIO | Divergência | 106 | 24 | 14 | Sim |
| A8 | RUIM | MÉDIO | Divergência | 53 | 28 | 12 | Sim |
| A9 | RUIM | RUIM | Acerto | 49 | 16 | 16 | Sim |
| A10 | RUIM | RUIM | Acerto | 74 | 26 | 11 | Não |
| A11 | RUIM | RUIM | Acerto | 70 | 17 | 14 | Sim |
| A12 | RUIM | RUIM | Acerto | 90 | 15 | 9 | Sim |
| A13 | RUIM | MÉDIO | Divergência | 85 | 23 | 12 | Sim |
| B1 | BOM | MÉDIO | Divergência | 61 | 26 | 13 | Sim |
| B2 | BOM | RUIM | Divergência | 46 | 25 | 14 | Não |
| B3 | RUIM | MÉDIO | Divergência | 107 | 26 | 19 | Não |
| B4 | BOM | MÉDIO | Divergência | 88 | 29 | 16 | Sim |
| B5 | BOM | — | Sem nota | 29 | — | — | — |
| B6 | BOM | — | Sem nota | 18 | — | — | — |
| B7 | BOM | MÉDIO | Divergência | 37 | 28 | 13 | Sim |
| B8 | BOM | MÉDIO | Divergência | 43 | 23 | 12 | Sim |
| B9 | BOM | MÉDIO | Divergência | 32 | 27 | 13 | Sim |
| C1 | MÉDIO | RUIM | Divergência | 60 | 24 | 10 | Não |
| C2 | MÉDIO | RUIM | Divergência | 51 | 25 | 12 | Não |
| C3 | MÉDIO | MÉDIO | Acerto | 41 | 29 | 10 | Sim |
| C4 | MÉDIO | MÉDIO | Acerto | 60 | 26 | 10 | Sim |
| C5 | MÉDIO | MÉDIO | Acerto | 50 | 28 | 9 | Sim |
| C6 | MÉDIO | MÉDIO | Acerto | 33 | 27 | 14 | Sim |
| C7 | MÉDIO | MÉDIO | Acerto | 48 | 27 | 11 | Sim |
| C8 | MÉDIO | MÉDIO | Acerto | 50 | 29 | 14 | Sim |
| C9 | MÉDIO | RUIM | Divergência | 69 | 26 | 14 | Não |
