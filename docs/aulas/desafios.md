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

Na reprodução anterior, o bloco M15 passou na checagem de colunas em 7 de 160 amostras com pelo menos 30 velas fechadas. As amostras incluem imagens do mesmo quarto de hora. Essa contagem mede disponibilidade, não precisão nem quantidade de regiões M15.

1. Escolher um trecho M1 com horário visível. Conferir manualmente os 15 candles do quarto anterior, o primeiro e último minuto e os dois extremos.
2. Comparar com o detector. Separar vela ausente, coluna deslocada, horário incorreto e histórico fora da tela. Repetir em outro zoom.
3. Se faltar uma vela, preservar a ausência de referência. Se a falha for visual, corrigir a detecção antes de avaliar OCR. Considerar calibração de preços quando for necessário reunir dados de escalas diferentes.
4. Registrar trecho, resultado antes e depois, efeito na prévia e decisão de manter, ajustar, adiar ou descartar. Não alterar o filtro de sinais durante este diagnóstico.
