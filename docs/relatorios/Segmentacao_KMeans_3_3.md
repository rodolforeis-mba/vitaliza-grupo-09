# Segmentação dos assinantes por K-Means (item 3.3)

Este relatório refaz a segmentação da etapa 1 depois da análise exploratória do item 3.2. A base são os **14.319 assinantes pagantes em 01/09/2026**, com o comportamento de julho e agosto. A saída de setembro só foi cruzada depois que os grupos estavam formados.

## Em resumo

- **Cinco grupos:** quatro do K-Means e um de quem não treinou nos dois meses.
- **O que separa os grupos é onde e quanto a pessoa treina,** além de há quanto tempo assina.
- **A saída de setembro depende menos do grupo do que da renovação.** Quem já tinha desligado a renovação antes de 01/09 saiu 19,1% das vezes. Quem estava com ela ligada saiu 2,2%.

## Como os grupos foram formados

| Passo | O que foi feito | Por quê |
| --- | --- | --- |
| Medidas | Treinos válidos (raiz quadrada), parcela ao ar livre e tempo de assinatura (logaritmo), padronizados | Aprovadas pelo grupo no item 3.2: uma medida por dimensão, sem repetir a frequência |
| Quem não treinou | 1.127 pessoas formam o grupo **Sem treino**, antes do K-Means | Sem treino não existe parcela ao ar livre; preencher com zero as confundiria com quem treina em ambiente fechado |
| K-Means | 13.192 assinantes que treinaram; `k-means++`, 20 inícios, semente 42 | Mesma configuração da etapa 1 |
| Escolha do K | De 2 a 8, pelas quatro lentes da aula | Ver abaixo |

![Escolha do K](../../saidas/segmentacao/escolha_k.png)

| K | Silhueta | Estabilidade mínima | Menor grupo |
| ---: | ---: | ---: | ---: |
| 2 | 0,329 | 1,00 | 40,5% |
| 3 | 0,323 | 0,98 | 25,1% |
| **4** | **0,337** | **0,98** | **13,2%** |
| 5 | 0,317 | 0,95 | 13,1% |
| 6 | 0,311 | 0,97 | 9,4% |
| 7 | 0,313 | 0,48 | 6,7% |
| 8 | 0,314 | 0,92 | 6,7% |

**Escolhemos K = 4.** A silhueta quase não muda entre os K (de 0,31 a 0,34, sinal de uma estrutura fraca), então ela não diferencia bem as opções, e a inércia cai sem um "cotovelo" claro. O que decidiu foi a estabilidade e a utilidade: o resultado se repete quando o K-Means é treinado em 80% da base (estabilidade mínima de 0,98 em 10 sorteios), o menor grupo tem 13% de quem treinou e cada grupo leva a uma ação diferente. Com K = 3, a maior parte dos Esporádicos ao ar livre se junta aos Novos, públicos que pedem ações opostas (renovação e onboarding).

## Os cinco grupos

![Perfil dos grupos](../../saidas/segmentacao/grupos.png)

| Grupo | Assinantes | Treinos em 2 meses | Ao ar livre | Tempo de assinatura | Plano anual | O que se destaca |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Frequentes ao ar livre | 4.121 (28,8%) | 25 | 81% | 305 dias | 52% | 97,5% com a renovação ligada |
| Treino em ambiente fechado | 4.701 (32,8%) | 18 | 14% | 307 dias | 54% | Mais citam cuidar da mente (17,5%); quase ninguém cita performance (5%) |
| Esporádicos ao ar livre | 2.623 (18,3%) | 6 | 88% | 328 dias | 75% | 44% já tinham desligado a renovação |
| Novos | 1.747 (12,2%) | 10 | 71% | 24 dias | 36% | 28% vieram por influenciador (13% a 15% nos demais) |
| Sem treino | 1.127 (7,9%) | 0 | — | 380 dias | 99% | 49% já tinham desligado a renovação |

![Mapa dos grupos](../../saidas/segmentacao/mapa_grupos.png)

A parcela ao ar livre divide a base em duas partes, como o item 3.2 já indicava. Entre quem treina fora, a frequência separa Frequentes de Esporádicos. O tempo de assinatura isola os Novos.

Idade, sexo, região, relógio e nível declarado quase não mudam entre os grupos. Eles servem para descrever as pessoas, não para separá-las.

## A saída de setembro

![Saída por grupo](../../saidas/segmentacao/saida_setembro.png)

| Grupo | Saída | Renovação ligada | Renovação já desligada |
| --- | ---: | ---: | ---: |
| Frequentes ao ar livre | 2,9% | 2,1% (de 4.018) | 34,0% (de 103) |
| Treino em ambiente fechado | 4,0% | 1,7% (de 4.194) | 23,3% (de 507) |
| Esporádicos ao ar livre | 7,5% | 2,4% (de 1.481) | 14,1% (de 1.142) |
| Novos | 5,2% | 4,0% (de 1.682) | 35,4% (de 65) |
| Sem treino | 10,6% | 0,7% (de 574) | 21,0% (de 553) |
| **Total** | **5,0%** | **2,2%** | **19,1%** |

453 das 714 saídas (63%) foram de quem já tinha desligado a renovação antes de 01/09. A devolutiva citava 452; a diferença deve vir do ajuste de fuso dos eventos da loja.

O que isso significa para a ação:
- **Grupos Sem treino e Esporádicos ao ar livre:** a saída maior vem de quem já desligou a renovação. Com a renovação ligada, saem pouco. A ação precisa chegar antes do desligamento.
- **Novos:** são o grupo que mais sai com a renovação ligada (4,0%), porque a maioria está no plano mensal.

São associações, não causas. O modelo de saída (próxima etapa) vai medir o risco de cada pessoa.

## Conferências

| Teste | Resultado | Leitura |
| --- | --- | --- |
| Outras três sementes | ARI de 0,98 a 1,00 | O resultado não depende do sorteio inicial |
| Tendência como quarta medida (10.909 com tendência) | ARI de 0,71 | Parte das pessoas muda de grupo. A tendência fica de fora porque falta para 18% da base |
| Clusters da etapa 1 | ARI de 0,32 | Os grupos mudaram bastante |

![Comparação com a etapa 1](../../saidas/segmentacao/comparacao_etapa1.png)

O que mudou em relação à etapa 1:
- **Moderados guiados** viraram Treino em ambiente fechado (95%).
- **Novos em aceleração** viraram Novos (92%).
- **Pouco ativos** se dividiram: 54% não treinaram, 25% são Esporádicos ao ar livre e 18% treinam em ambiente fechado. Na etapa 1, o painel do BI não contava os treinos do relógio, e parte dessas pessoas treinava: entre os antigos Pouco ativos que agora aparecem treinando, 72% têm relógio cadastrado, contra 38% na base toda.
- **Frequentes** se dividiram entre quem treina fora e quem treina em ambiente fechado.

## Base de 30/09

O score de contato é de 30/09, então a persona também precisa ser. O mesmo modelo de 01/09 (mesma padronização, mesmos centros e nomes) foi aplicado a agosto e setembro, sem treinar de novo (`src/segmentacao/classificar_3009.py`).

- **Conferência:** o ajuste refeito reproduz os grupos de 01/09 para os 14.319 assinantes.
- **Quem entrou em setembro:** dos 1.148, 1.133 caem em Novos, 6 em Frequentes ao ar livre, 5 em Sem treino e 4 em Treino em ambiente fechado.
- **Migração:** 81% dos assinantes antigos ficam no mesmo grupo. A maior troca é de Novos para Frequentes ao ar livre (456) e para Treino em ambiente fechado (380): ganharam tempo de casa.

| Grupo | 01/09 (dos 14.753) | 30/09 |
| --- | ---: | ---: |
| Treino em ambiente fechado | 4.513 | 4.882 |
| Frequentes ao ar livre | 4.002 | 4.506 |
| Esporádicos ao ar livre | 2.427 | 2.399 |
| Novos | 1.656 | 1.893 |
| Sem treino | 1.007 | 1.073 |
| Entrou em setembro | 1.148 | — |

Tabela completa: [`migracao_0109_3009.csv`](../../saidas/segmentacao/migracao_0109_3009.csv).

## Limites

- Os grupos descrevem julho e agosto; uma pessoa pode mudar de grupo nos meses seguintes.
- Cadastro e relógio são um retrato de 01/10.
- A renovação desligada vem dos eventos da assinatura; vale o último evento antes de 01/09.

Os números vêm de [saidas/segmentacao](../../saidas/segmentacao/). As decisões estão em [decisoes.md](../../decisoes.md).
