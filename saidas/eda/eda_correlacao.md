# EDA · distribuições e correlação com o churn

Coorte: 14.319 assinaturas pagantes em 01/09/2026; saída = assinatura terminada em setembro/2026 (714 saídas, churn de 4,99%). Variáveis: as sete do K-Means, medidas em julho e agosto (antes da saída). Gerado por `src/eda/eda_correlacao.py` a partir de `src/etapa2/kmeans_reproducao.py`, que reproduz exatamente os cinco clusters publicados (tamanhos, churn e inércia 34.532). Só números agregados.

## Gráficos e a pergunta que cada um responde

| Arquivo | Pergunta |
| --- | --- |
| `01_distribuicoes_variaveis.png` | Como cada variável se distribui? A média está longe da mediana? |
| `02_boxplot_saiu_ficou.png` | Quem saiu em setembro se comportava diferente em julho e agosto? |
| `03_churn_por_faixa.png` | Em que faixa de cada variável o churn se concentra? |
| `04_correlacao_spearman.png` | Quais variáveis andam juntas e quais acompanham a saída? |
| `05_separacao_auc.png` | Qual variável, sozinha, mais separa quem saiu de quem ficou? |
| `06_boxplot_clusters.png` | O que distingue cada cluster? |
| `07_churn_por_cluster.png` | Quanto cada cluster saiu, com que incerteza e que parte das saídas concentra? |

## Centro e dispersão de cada variável

| Variável | Média | Mediana | Desvio padrão | CV | Mediana de quem ficou | Mediana de quem saiu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Treinos registrados (jul+ago) | 12,00 | 8,00 | 12,40 | 103% | 8,00 | 3,00 |
| Dias ativos (jul+ago) | 10,01 | 7,00 | 9,18 | 92% | 8,00 | 3,00 |
| Sessões no app (jul+ago) | 16,64 | 11,00 | 15,09 | 91% | 12,00 | 6,00 |
| Treinos válidos detalhados (jul+ago) | 17,01 | 15,00 | 13,18 | 77% | 16,00 | 6,00 |
| Tempo de assinatura (dias) | 420,49 | 274,00 | 461,75 | 110% | 269,00 | 342,00 |
| Tendência ago vs jul (−1 a +1) | 0,07 | 0,00 | 0,29 | 433% | 0,00 | 0,00 |
| Fração dos treinos ao ar livre | 0,46 | 0,67 | 0,40 | 87% | 0,71 | 0,12 |

## Força de separação e correlação com a saída

| Variável | AUC univariada | Direção | Spearman com churn |
| --- | ---: | --- | ---: |
| Treinos válidos detalhados (jul+ago) | 0,668 | quem saiu tem valor menor | -0,127 |
| Dias ativos (jul+ago) | 0,642 | quem saiu tem valor menor | -0,108 |
| Treinos registrados (jul+ago) | 0,639 | quem saiu tem valor menor | -0,105 |
| Sessões no app (jul+ago) | 0,636 | quem saiu tem valor menor | -0,102 |
| Tendência ago vs jul (−1 a +1) | 0,585 | quem saiu tem valor menor | -0,065 |
| Fração dos treinos ao ar livre | 0,557 | quem saiu tem valor menor | -0,043 |
| Tempo de assinatura (dias) | 0,510 | quem saiu tem valor maior | 0,007 |

## Correlação de Spearman entre as variáveis

| | treinos_bi | dias_ativos | sessoes_app | treinos_validos | tempo_assinatura_dias | tendencia_atividade | fracao_ar_livre | churn_setembro |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| treinos_bi | 1,00 | 1,00 | 0,99 | 0,78 | -0,03 | 0,05 | 0,25 | -0,11 |
| dias_ativos | 1,00 | 1,00 | 0,99 | 0,79 | -0,02 | 0,04 | 0,25 | -0,11 |
| sessoes_app | 0,99 | 0,99 | 1,00 | 0,77 | -0,01 | 0,03 | 0,24 | -0,10 |
| treinos_validos | 0,78 | 0,79 | 0,77 | 1,00 | 0,00 | 0,02 | 0,23 | -0,13 |
| tempo_assinatura_dias | -0,03 | -0,02 | -0,01 | 0,00 | 1,00 | -0,22 | -0,08 | 0,01 |
| tendencia_atividade | 0,05 | 0,04 | 0,03 | 0,02 | -0,22 | 1,00 | 0,05 | -0,06 |
| fracao_ar_livre | 0,25 | 0,25 | 0,24 | 0,23 | -0,08 | 0,05 | 1,00 | -0,04 |
| churn_setembro | -0,11 | -0,11 | -0,10 | -0,13 | 0,01 | -0,06 | -0,04 | 1,00 |

## Churn por faixa

| Variável | Faixa | Assinantes | Churn |
| --- | --- | ---: | ---: |
| Treinos registrados (jul+ago) | 0–2 | 2.864 | 10,30% |
| Treinos registrados (jul+ago) | 2–5 | 2.864 | 4,26% |
| Treinos registrados (jul+ago) | 5–12 | 2.863 | 3,98% |
| Treinos registrados (jul+ago) | 12–21 | 2.864 | 3,84% |
| Treinos registrados (jul+ago) | 21–118 | 2.864 | 2,55% |
| Dias ativos (jul+ago) | 0–2 | 2.864 | 10,37% |
| Dias ativos (jul+ago) | 2–5 | 2.864 | 4,16% |
| Dias ativos (jul+ago) | 5–11 | 2.863 | 4,02% |
| Dias ativos (jul+ago) | 11–18 | 2.864 | 3,77% |
| Dias ativos (jul+ago) | 18–52 | 2.864 | 2,62% |
| Sessões no app (jul+ago) | 0–4 | 2.864 | 9,99% |
| Sessões no app (jul+ago) | 4–8 | 2.864 | 4,57% |
| Sessões no app (jul+ago) | 8–16 | 2.863 | 3,91% |
| Sessões no app (jul+ago) | 16–28 | 2.864 | 3,84% |
| Sessões no app (jul+ago) | 28–147 | 2.864 | 2,62% |
| Treinos válidos detalhados (jul+ago) | 0–4 | 2.864 | 11,10% |
| Treinos válidos detalhados (jul+ago) | 4–12 | 2.864 | 5,13% |
| Treinos válidos detalhados (jul+ago) | 12–19 | 2.863 | 3,60% |
| Treinos válidos detalhados (jul+ago) | 19–27 | 2.864 | 2,51% |
| Treinos válidos detalhados (jul+ago) | 27–118 | 2.864 | 2,58% |
| Tempo de assinatura (dias) | 1–100 | 2.864 | 4,64% |
| Tempo de assinatura (dias) | 100–212 | 2.864 | 3,88% |
| Tempo de assinatura (dias) | 212–348 | 2.863 | 5,73% |
| Tempo de assinatura (dias) | 348–601 | 2.864 | 5,87% |
| Tempo de assinatura (dias) | 601–2.184 | 2.864 | 4,82% |
| Tendência ago vs jul (−1 a +1) | queda forte | 1.387 | 10,24% |
| Tendência ago vs jul (−1 a +1) | queda | 2.427 | 4,29% |
| Tendência ago vs jul (−1 a +1) | estável | 4.278 | 6,24% |
| Tendência ago vs jul (−1 a +1) | alta | 3.581 | 2,23% |
| Tendência ago vs jul (−1 a +1) | alta forte | 2.646 | 4,57% |
| Fração dos treinos ao ar livre | 0 | 3.817 | 7,75% |
| Fração dos treinos ao ar livre | 0–25% | 3.128 | 3,10% |
| Fração dos treinos ao ar livre | 50–75% | 1.439 | 4,52% |
| Fração dos treinos ao ar livre | 75–99% | 4.039 | 3,76% |
| Fração dos treinos ao ar livre | 100% | 1.896 | 5,49% |

## Churn por cluster

| Cluster | Assinantes | Saídas | Churn | % das saídas |
| --- | ---: | ---: | ---: | ---: |
| C0 Moderados guiados | 2.374 | 85 | 3,58% | 11,9% |
| C1 Frequentes | 5.434 | 161 | 2,96% | 22,5% |
| C2 Moderados ao ar livre | 3.114 | 166 | 5,33% | 23,2% |
| C3 Pouco ativos | 2.082 | 243 | 11,67% | 34,0% |
| C4 Novos em aceleração | 1.315 | 59 | 4,49% | 8,3% |

## Limites

- Correlação e AUC são associações observadas em um único mês (setembro/2026); não provam causa.
- O churn de um mês depende do ciclo do plano: o anual só sai na renovação, o que mistura tempo de assinatura e oportunidade de sair.
- AUC univariada mede quanto cada variável separa sozinha; não é desempenho de modelo preditivo (entrega de 20/12).
