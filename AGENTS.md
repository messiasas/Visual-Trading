# Visual Trading

## Ao iniciar um chat neste projeto

1. Leia [CONTEXTO_PROJETO.md](CONTEXTO_PROJETO.md), em especial o ponto de retomada, e confira `git status -sb`. Preserve alterações locais e confira o código antes de assumir que o registro continua atual.
2. Para os desafios técnicos, consulte [o roteiro](docs/aulas/desafios.md). Para decisões de Price Action e novas aulas, consulte [as notas do módulo](docs/aulas/01-estrutura-e-ciclo.md). Separe o que o professor apresentou, o que o usuário decidiu e o que é hipótese experimental.
3. Siga o pedido atual do usuário. Se ele pedir para continuar, retome a etapa em aberto. Trabalhe em um tópico por vez e aguarde a validação do usuário antes de avançar de etapa. Uma dúvida sobre o comportamento não implica autorização para mudar a estratégia.

## Como trabalhar

- Responda em português brasileiro. Priorize funcionalidades, limitações e passos curtos para testar. Evite explicar o código em detalhe, salvo pedido.
- Preserve a interface limpa e a operação em simulação. Não envie ordens à corretora. Respeite o veto a sinais contra a tendência M1.
- Ao receber novas aulas, documente exemplos, tempos, ressalvas e relações com as anteriores. A revisão integral do módulo aguarda o usuário informar que terminou o envio. Ajustes pontuais explicitamente solicitados podem ser feitos antes.
- Para alterações de comportamento, inclua testes de regressão e rode `.\.venv\Scripts\python.exe -m unittest discover` na raiz. Diferencie teste automatizado, reprodução de gravação e validação ao vivo. Evite usar candles futuros para justificar decisões passadas.
- Ao concluir uma etapa ou obter evidência relevante, atualize o ponto de retomada em `CONTEXTO_PROJETO.md` e os documentos pertinentes em `docs/aulas/`. Registre o que mudou, resultados, pendências e o próximo teste. Preserve o histórico de decisões sem duplicar transcrições.
- Não inclua vídeos, capturas pessoais ou arquivos temporários em commits. Faça commit ou push apenas quando solicitado.
