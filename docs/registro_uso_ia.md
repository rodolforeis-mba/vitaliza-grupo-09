# Registro verificável de uso de IA e revisão humana

Este registro reúne apenas evidências que aparecem nas descrições e revisões dos PRs do repositório. Não reconstitui prompts que não foram preservados e não atribui decisões a integrantes sem evidência.

| Frente | Evidência registrada | O que foi conferido por pessoa | Decisão observável |
|---|---|---|---|
| Item 3.3 · segmentação | PR #4, aberto por Gabriel, com descrição dos testes, das três medidas, do K=4 e dos pontos para avaliação | Gabriela registrou review **APPROVED** em 12/12/2026; informou execução com a base original, 10 testes OK, reprodução das tabelas e avaliação de K, Sem treino, tendência, nomes e fuso | Manter três medidas, K=4 e grupo Sem treino; documentar silhueta modesta e diferença de fuso |
| Item 3.4 · personas | PR #7, aberto por Gabriel, com cinco personas, valor, risco, motivos e ações propostas | Gabriela registrou review **COMMENTED** após o merge; informou execução com a base original e apontou que uma taxa única misturava riscos mensal e anual, além de recomendar testes com controle para ações | Separar risco mensal e anual no aniversário; tratar ações como hipóteses; testar lembretes e CS antes de escalar |
| Dashboard | PR #9, aberto por Rodolfo | Thiago registrou review **APPROVED** limitado ao HTML; conferiu números com CSVs e relatórios e declarou que não reexecutou o processamento das bases brutas | Aprovar a consolidação visual do dashboard, sem afirmar revalidação integral das análises |

## O que este registro não comprova

- Não contém transcrições completas dos prompts ou respostas de IA.
- Não demonstra, por si só, a contribuição técnica de todos os cinco integrantes.
- Não substitui revisão de código, execução com dados originais ou aprovação do professor.
- Não autoriza atribuir a uma pessoa uma decisão que não esteja registrada no Git.

## Complementação pelo grupo

Cada integrante deve acrescentar somente interações e decisões reais que consiga comprovar: problema apresentado à IA, saída relevante, conferência feita, alteração aceita ou rejeitada e commit/PR correspondente. Não preencher lacunas com reconstruções ou atribuições retroativas.
