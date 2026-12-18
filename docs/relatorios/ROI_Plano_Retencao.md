# ROI do plano de retenção

Resumo da planilha [`saidas/roi/Vitaliza_ROI.xlsx`](../../saidas/roi/Vitaliza_ROI.xlsx), gerada por `src/roi/planilha.py`. As fórmulas estão abertas: ao mudar uma premissa, todos os números se atualizam. Os números valem para um ciclo do plano, a janela de 60 dias a partir de 30/09/2026.

## Resultado

O plano contata 5.513 mensais (1.500 por WhatsApp e 4.013 por push e e-mail) e 108 anuais no piloto do CS. Os cenários usam o efeito do desafio no mensal medido na campanha de agosto: −3,5 pp, com intervalo de 95% de −1,0 a −5,9 pp.

| | Pessimista | Base | Otimista |
| --- | ---: | ---: | ---: |
| Redução da saída no mensal | 1,0 pp | 3,5 pp | 5,9 pp |
| Saídas evitadas | 55 | 193 | 325 |
| Valor retido (margem de 3 meses) | R$ 4.915 | R$ 17.201 | R$ 28.996 |
| Custo total | R$ 2.730 | R$ 2.730 | R$ 2.730 |
| Resultado | R$ 2.185 | R$ 14.471 | R$ 26.266 |
| **ROI** | **0,8x** | **5,3x** | **9,6x** |
| Payback | 1,7 mês | 0,5 mês | 0,3 mês |
| Custo por saída evitada | R$ 49,52 | R$ 14,15 | R$ 8,39 |
| ROI pelo LTV (teto) | 6,9x | 26,5x | 45,4x |
| Retenção em 60 dias do mensal com renovação ligada (controle → tratado) | 88,9% → 89,9% | 88,9% → 92,4% | 88,9% → 94,8% |
| Churn mensal da base (hoje 6,6%; 5,6% em 2025) | 6,4% | 5,9% | 5,5% |

O plano se paga nos três cenários. Um ciclo dura 60 dias: o custo de R$ 2.730 equivale a cerca de R$ 1,4 mil por mês, ou 3,4% do orçamento de CRM (R$ 40 mil por mês). No cenário base, o plano leva o churn mensal de 6,6% para 5,9% e fecha cerca de dois terços da distância até os 5,6% de 2025.

**Base dos KPIs.** O controle é sorteado entre os mensais com a renovação ligada, que saem 11,1% em 60 dias no teste (`saidas/modelo/corte_contatavel.csv`), e não 14,7% como o mensal inteiro. Os 14,7% continuam só no LTV. Aplicar a esse público o efeito de 3,5 pp, medido em agosto sobre um controle com 14,6% de saída, é uma premissa: a semana 6 do piloto confere se ela se sustenta.

**Capacidade de WhatsApp.** O teto é de 1.500 mensagens por mês, e o ciclo usa 1.500 em dois meses: metade da capacidade, porque o efeito do canal não foi medido. Se, na semana 6, o grupo do WhatsApp sair menos que o de push e e-mail, o segundo mês usa as outras 1.500.

## O que os números mostram

1. **O piloto do CS é 71% do custo.** São R$ 1.944 de R$ 2.730, com efeito zero nos três cenários. A campanha não reduziu a saída no anual, então o piloto é o custo de aprender, com grupo de controle. Só o mensal tem ROI de 5,3x a 35,9x.
2. **O piloto precisa reduzir a saída do anual em 8,8 pp para se pagar.** O WhatsApp precisa de 0,45 pp no mensal, e push e e-mail, de 0,01 pp.
3. **O cupom não cabe.** Dar 30% de desconto por 3 meses aos 5.513 mensais custaria cerca de R$ 199 mil se todos usassem, cinco vezes o orçamento. O cupom só empata com o desafio se no máximo cerca de 5% do público usar o desconto.
4. **A IA custa pouco.** São R$ 8,83 de tokens e R$ 137 de servidor por ciclo. Os tokens cobrem uma chamada de geração por pessoa contatada, que retorna duas variantes. O custo é estimado com 1.500 tokens de entrada e 250 de saída por chamada; não é medição de uso real.

## Premissas principais

| Premissa | Valor | Fonte |
| --- | ---: | --- |
| Margem mensal do plano mensal | R$ 29,72 | Enunciado, seção 03: R$ 39,90, taxa da loja de 15% e custo de servir de R$ 4,20 |
| Valor de uma saída evitada no mensal | R$ 89,15 | Aula 9: margem × 3 meses |
| Margem de um ano do anual | R$ 204,52 | R$ 299,90 líquido da loja, menos 12 × R$ 4,20 |
| Saída do mensal por mês | 7,6% | 14,7% em 60 dias na base de teste do modelo |
| LTV do mensal | R$ 389,11 | Margem mensal ÷ saída mensal |
| Custo por contato | R$ 0,01 (push e e-mail) · R$ 0,40 (WhatsApp) · R$ 18 (CS) | Enunciado, seção 03 |
| Custo de IA por chamada (duas variantes) | R$ 0,0016 | Claude Haiku 5.5: premissa de 1.500 tokens de entrada e 250 de saída |
| Servidor do app | US$ 12 por mês (R$ 137 por ciclo) | Premissa do grupo: Amazon Lightsail, Linux 2 GB, tabela da AWS em 17/12/2026 |

A lista completa, com as fontes, está na aba Premissas.

## Limitações

- O efeito do desafio foi medido por push e e-mail. No WhatsApp, a planilha usa o mesmo efeito: é premissa.
- O efeito é a média da campanha no mensal. O plano contata quem tem mais risco; se o efeito crescer com o risco, a conta está subestimada.
- A campanha mediu um desafio único de 6 semanas. O desafio por perfil (decisão D4 do [diário](Diario_Decisoes.md)) usa o mesmo efeito, e o grupo de controle de cada perfil vai mostrar se ele muda.
- A taxa da loja (15%) é a maior entre os canais. Para quem paga por cartão ou Pix, a margem é maior.
