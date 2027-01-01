# Coleta de gráficos

## Origem da captura

Na tela inicial, escolha um monitor ou **Escolher janela**. A lista identifica janelas do executável IQ Option.exe pelo número da janela no Windows. **Localizar** traz a instância para a frente. **Analisar** restaura a janela se preciso. Use **Outra janela** no primeiro painel para adicionar uma segunda instância. Cada painel acompanha a aba exibida naquela janela e tem memória, prévia e configuração de TESTES próprias. Os prints de janela mostram seu identificador no rodapé.

Janelas podem ficar sobrepostas. Manter as plataformas restauradas. Quando minimizadas ou sem imagens novas, a captura pausa. **Parar** interrompe apenas aquela análise. Fechar o painel principal encerra todas. A captura de janelas usa windows-capture, sem recorrer à tela inteira se a janela fechar. Teste ao vivo breve com duas instâncias confirmou captura simultânea, sem ordens. Falta avaliar desempenho prolongado.

## TESTES para revisão visual

Marcar uma ou mais opções e escolher **Iniciar nova sessão**. Todas as colunas selecionadas devem coincidir simultaneamente. Dentro da mesma coluna, qualquer opção marcada serve. Colunas vazias são ignoradas.

**Intervalo entre prints** em minutos e segundos. A primeira combinação válida gera captura imediata. Após salvar, o intervalo impede novas capturas mesmo se os filtros deixarem de coincidir e voltarem. Quando o prazo acaba, a primeira leitura válida gera outro print e inicia novo intervalo. Zero ou vazio registra uma vez por ocorrência. Parar o monitor preserva o prazo, o total e os filtros. Uma nova sessão começa sem espera.

Cada PNG inclui o monitor com marcações, data, hora, classificações e filtros ativos. Limite global de 30 PNG por sessão. **Abrir prints** abre a pasta local `prints_testes`, separada do treinamento e ignorada pelo Git. Outros conteúdos visíveis no monitor podem aparecer. **Desativar** interrompe as capturas sem parar a análise. RRC continua pausado.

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
