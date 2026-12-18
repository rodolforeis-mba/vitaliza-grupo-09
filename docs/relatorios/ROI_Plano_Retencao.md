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

## Plano em ondas: como usar o saldo do orçamento

O plano acima usa 3,4% do orçamento de CRM. O saldo, de cerca de R$ 77 mil por ciclo, não é meta de gasto: os tetos de WhatsApp e CS limitam o alcance antes do dinheiro. O saldo financia duas ondas a mais, ordenadas da pessoa mais fácil de reter para a mais difícil. Cada onda começa como piloto, com metade em controle, e só escala se passar do efeito mínimo para se pagar. A conta está na aba **Plano em ondas** da planilha.

| | Onda 1 · já aprovada | Onda 2 · mensal que acabou de desligar | Onda 3 · anual desligado perto do vencimento |
| --- | --- | --- | --- |
| Por que nesta ordem | Ainda não decidiram sair; efeito medido | Decidiram há pouco; 99% saem | Decidiram há meses; 96% saem; ligação custa R$ 18 |
| Canal e oferta | WhatsApp e push com o desafio; CS no anual | WhatsApp no dia seguinte: religue a renovação e ganhe 30% por 3 meses | Ligação do CS: religue a renovação e ganhe 1 mês grátis |
| Público por ciclo | 5.621 | 730 (657 tratados depois de escalar) | 533 (480 tratados, no teto do CS) |
| Religam sem contato | — | 1,7% | 7,1% |
| Efeito mínimo para se pagar | medido: −3,5 pp de saída | 1,9 pp a mais de religação que o controle | 10,6 pp a mais de religação que o controle |
| Efeito para dimensionar (a testar) | 3,5 pp | 5,6 pp (o cupom no mensal em agosto) | 15 pp (meta do piloto) |
| Custo por ciclo, escalado | R$ 2.730 | R$ 1.984 | R$ 10.886 |
| Custo do piloto | — | R$ 368 | R$ 5.199 |
| Saídas evitadas por ciclo | 193 | 37 | 72 |
| Redução do churn mensal | 0,65 pp | 0,12 pp | 0,24 pp |
| Quando | Out-nov/2026 | Piloto de meados de nov a meados de jan | Piloto em dez/2026, antes de jan/2027 |
| O que destrava | — | Semana 6 da onda 1: mais adesão ao desafio no tratado e desligamento igual ou menor | Piloto do CS da onda 1 sem aumento de desligamento |

**Com as três ondas escaladas:** R$ 15,6 mil por ciclo (19,5% do CRM), 302 saídas evitadas e churn de 6,6% para 5,6%, o nível de 2025. O ROI do conjunto é de 1,3x. As ondas 2 e 3 rendem menos que a onda 1 (0,7x e 0,4x), mas se pagam e chegam a quem já decidiu sair.

**Se os pilotos falharem:** a perda máxima é o custo dos dois pilotos, cerca de R$ 5,6 mil. O plano volta para a onda 1.

**A oferta é condicionada.** Só ganha o desconto quem religa a renovação. Quem religaria sem contato também ganha (1,7% no mensal e 7,1% no anual), e esse custo está na conta. Na campanha de agosto, push e e-mail não recuperaram quem já tinha desligado (cerca de 29% saíram com ou sem mensagem). Por isso, as ondas 2 e 3 testam outro canal e outra oferta, como o relatório da campanha recomendou.

**Por que a onda 3 importa:** o diagnóstico mostra que a alta de 2026 veio de três choques. O preço do mensal e a falha de GPS no Android já passaram. A terceira causa, mais anuais chegando ao aniversário, vai continuar: em janeiro de 2027 renovam 955 anuais, e 320 deles já tinham desligado a renovação em 30/09 ([`Diagnostico_Causas_Churn.md`](Diagnostico_Causas_Churn.md)).

**Fora do CRM, sem custo de campanha:**
- aviso antes do próximo reajuste, com preço mantido para quem religar a renovação;
- teste da versão no Android antes de publicar, além de fechar os chamados abertos;
- sugestão do próximo objetivo quando a prova ou a meta termina.

Os públicos e as taxas de base vêm de `src/roi/ondas_publico.py` ([`ondas_publico.csv`](../../saidas/roi/ondas_publico.csv)).

## Limitações

- O efeito do desafio foi medido por push e e-mail. No WhatsApp, a planilha usa o mesmo efeito: é premissa.
- O efeito é a média da campanha no mensal. O plano contata quem tem mais risco; se o efeito crescer com o risco, a conta está subestimada.
- A campanha mediu um desafio único de 6 semanas. O desafio por perfil (decisão D4 do [diário](Diario_Decisoes.md)) usa o mesmo efeito, e o grupo de controle de cada perfil vai mostrar se ele muda.
- A taxa da loja (15%) é a maior entre os canais. Para quem paga por cartão ou Pix, a margem é maior.
