# ROI do plano de retenção

Resumo da planilha [`saidas/roi/Vitaliza_ROI.xlsx`](../../saidas/roi/Vitaliza_ROI.xlsx), gerada por `src/roi/planilha.py`. As fórmulas estão abertas: ao mudar uma premissa, todos os números se atualizam. Os números valem para um ciclo do plano, a janela de 60 dias a partir de 30/09/2026.

## Resultado

O plano contata 5.513 mensais (1.500 por WhatsApp e 4.013 por push e e-mail) e 108 anuais no piloto do CS. Os cenários usam o efeito do desafio no mensal medido na campanha de agosto: −3,5 pp, com intervalo de 95% de −1,0 a −5,9 pp.

| | Pessimista | Base | Otimista |
| --- | ---: | ---: | ---: |
| Redução da saída no mensal | 1,0 pp | 3,5 pp | 5,9 pp |
| Saídas evitadas | 55 | 193 | 325 |
| Valor retido (margem de 3 meses) | R$ 4.915 | R$ 17.201 | R$ 28.996 |
| Custo total | R$ 2.593 | R$ 2.593 | R$ 2.593 |
| Resultado | R$ 2.322 | R$ 14.608 | R$ 26.403 |
| **ROI** | **0,9x** | **5,6x** | **10,2x** |
| Payback | 1,6 mês | 0,5 mês | 0,3 mês |
| Custo por saída evitada | R$ 47,03 | R$ 13,44 | R$ 7,97 |
| ROI pelo LTV (teto) | 7,3x | 28,0x | 47,8x |

O plano se paga nos três cenários. O custo usa 6,5% do orçamento de CRM de R$ 40 mil.

## O que os números mostram

1. **O piloto do CS é 75% do custo.** São R$ 1.944 de R$ 2.593, com efeito zero nos três cenários. A campanha não reduziu a saída no anual, então o piloto é o custo de aprender, com grupo de controle. Só o mensal tem ROI de 6,6x a 43,7x.
2. **O piloto precisa reduzir a saída do anual em 8,8 pp para se pagar.** O WhatsApp precisa de 0,45 pp no mensal, e push e e-mail, de 0,01 pp.
3. **O cupom não cabe.** Dar 30% de desconto por 3 meses aos 5.513 mensais custaria cerca de R$ 199 mil se todos usassem, cinco vezes o orçamento. O cupom só empata com o desafio se no máximo cerca de 5% do público usar o desconto.
4. **A IA é o item mais barato.** R$ 8,83 para uma chamada de geração por pessoa contatada, que retorna duas variantes. O custo é estimado com 1.500 tokens de entrada e 250 de saída por chamada; não é medição de uso real.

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

A lista completa, com as fontes, está na aba Premissas.

## Limitações

- O efeito do desafio foi medido por push e e-mail. No WhatsApp, a planilha usa o mesmo efeito: é premissa.
- O efeito é a média da campanha no mensal. O plano contata quem tem mais risco; se o efeito crescer com o risco, a conta está subestimada.
- A campanha mediu um desafio único de 6 semanas. O desafio por perfil (decisão D4 do [diário](Diario_Decisoes.md)) usa o mesmo efeito, e o grupo de controle de cada perfil vai mostrar se ele muda.
- A taxa da loja (15%) é a maior entre os canais. Para quem paga por cartão ou Pix, a margem é maior.
