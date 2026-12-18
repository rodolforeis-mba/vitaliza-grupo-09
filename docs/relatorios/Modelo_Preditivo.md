# Modelo de saída em 60 dias e regra de contato

**Pergunta:** qual a chance de cada assinante pagante sair até 29/11/2026, e em quem vale a pena agir?

## Em resumo

- **O modelo separa bem quem sai de quem fica.** No teste, a AUC é de 0,926. Entre os 1.800 maiores riscos, 55,6% saíram, 5,3 vezes a média da base (10,5%).
- **Parte desse acerto não serve para agir.** Quem já desligou a renovação e tem o plano vencendo em 60 dias sai em 97% dos casos, e a campanha de agosto não mudou isso.
- **Onde a mensagem funciona, a previsão é mais fraca.** Entre os mensais com renovação ligada, a AUC é de 0,66. Os 1.500 maiores riscos desse grupo saíram 18,7%, contra 8,3% dos demais.
- **No anual, quase ninguém sai fora da renovação** (8 de 6.940). O risco existe só nos 60 dias antes do vencimento.

## Como ler as medidas

| Medida | O que quer dizer |
| --- | --- |
| **AUC** (área sob a curva ROC) | A chance de o modelo dar score maior a quem saiu do que a quem ficou, sorteando um de cada. 0,5 é o acaso; 1 é acertar sempre. |
| **AUC-PR** | Resume a precisão em todos os cortes. Serve melhor quando poucos saem, porque não se deixa levar pelos muitos que ficam. |
| **Precisão** | Dos contatados, quantos sairiam. Mede o desperdício de contato. |
| **Recall** | De quem saiu, quantos foram contatados. Mede quem passa sem contato. |
| **Lift** | Quantas vezes a saída do grupo contatado supera a do público todo. |
| **Validação cruzada** | O treino é dividido em partes; o modelo aprende com umas e é medido nas outras, várias vezes, antes de olhar o teste. |
| **Calibração** | Se um score de 20% corresponde de fato a 20% de saída. |

## Como foi feito

| Base | Retrato | Assinantes | Saíram em 60 dias |
| --- | --- | ---: | ---: |
| Treino | 31/05/2026 | 14.102 | 1.703 (12,1%) |
| Teste | 31/07/2026 | 14.032 | 1.469 (10,5%) |
| Aplicação | 30/09/2026 | 14.753 | a prever |

- **Sair** é a assinatura terminar nos 60 dias seguintes ao retrato. O teste reproduz os 14.032 ativos e as 1.469 saídas da Aula 6.
- **Separação no tempo.** O treino termina antes de o teste começar. Cada atributo usa só o que se sabia até o dia do retrato. Plano, canal e renovação vêm dos eventos, não do cadastro de 01/10.
- **24 atributos em 10 grupos:** plano e renovação, tempo de assinatura, frequência e tipo de treino (app e relógio, sem cópias), uso do app, renovação desligada, cobrança, canal, suporte e perfil declarado.

## Comparação dos modelos

Parâmetros e modelo foram escolhidos por validação cruzada no treino, pela AUC-PR. O teste só mediu.

| Modelo | AUC-PR no treino (validação cruzada) | AUC no teste | AUC-PR no teste | Precisão nos 1.800 | Recall nos 1.800 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Regressão logística** | **0,715** | **0,926** | 0,741 | 55,6% | 68,1% |
| Random Forest | 0,711 | 0,926 | 0,741 | 56,3% | 69,0% |
| Boosting | 0,706 | 0,923 | 0,725 | 55,2% | 67,7% |
| Árvore de decisão | 0,678 | 0,912 | 0,703 | 53,1% | 65,0% |
| Regra: renovação desligada | | 0,688 | 0,238 | 31,7% | 38,8% |

![AUC dos modelos com intervalo de 95%](../../saidas/modelo/comparacao_modelos.png)

Os quatro modelos ficam dentro do mesmo intervalo; a regra simples fica muito abaixo.

**Ficamos com a regressão logística.** Ela empata com o Random Forest (a diferença de AUC vai de −0,003 a +0,003, com 95% de confiança) e mostra o peso de cada fator por assinante, o que o app usa para explicar o risco.

Matriz de confusão nos 1.800 maiores riscos:

| | Saiu | Ficou |
| --- | ---: | ---: |
| **No topo** | 1.001 | 799 |
| **Fora do topo** | 468 | 11.764 |

![Matriz de confusão na base toda e no público contatado](../../saidas/modelo/matriz_confusao.png)

No público que recebe contato, o mesmo modelo acerta 281 de 1.500: a maior parte dos 1.001 acertos da base toda vem de quem já desligou a renovação.

## O que mais pesa

Queda da AUC quando o grupo de atributos é embaralhado entre as pessoas:

| Grupo | Queda da AUC |
| --- | ---: |
| Plano e momento da renovação | 0,311 |
| Renovação desligada | 0,096 |
| Frequência de treino | 0,014 |
| Tempo de assinatura | 0,008 |
| Os outros seis, cada um | até 0,005 |

![Importância por grupo de atributos](../../saidas/modelo/importancia_grupos.png)

O contrato diz **quando** a pessoa pode sair; a frequência de treino ajuda pouco depois disso. Esses pesos mostram associação, não causa.

## Onde o modelo erra

| Recorte do teste | Assinantes | Saíram | AUC |
| --- | ---: | ---: | ---: |
| Renovação desligada | 2.344 | 32,3% | 0,992 |
| Renovação ligada | 11.688 | 6,1% | 0,831 |
| Anual que renova em 60 dias, renovação ligada | 800 | 11,5% | 0,763 |
| Mensal com renovação ligada | 5.511 | 11,1% | 0,658 |

![AUC por recorte](../../saidas/modelo/auc_por_recorte.png)

- **Das 468 saídas fora dos 1.800, 409 são de mensais com renovação ligada.** Eles saem sem aviso forte nos dados.
- **Tirar a renovação desligada** reduz a AUC de 0,926 para 0,903. Um modelo treinado só com a renovação ligada não melhora a previsão nesse grupo.
- **O score fica acima do real no mensal.** Para os mensais com renovação ligada, o score médio é 16,4% e a saída foi de 11,1%, e isso vale em todos os decis. No controle da campanha, que não recebeu mensagem, a distância é menor.

![Calibração por decil](../../saidas/modelo/calibracao_decis.png)

**Decisão (opção A, 18/12):** o modelo não é recalibrado. O score serve para **ordenar** quem contatar; para estimar volume, o ROI e os KPIs usam a **taxa observada** no teste (11,1% no mensal com renovação ligada). Recalibrar mudaria o piloto do anual, o ROI e o deck a dois dias da entrega; fica para o próximo treino.

## Precisão e recall: qual corte usar

| Contatados | Precisão | Recall |
| ---: | ---: | ---: |
| 600 | 97,7% | 39,9% |
| 1.200 | 74,1% | 60,5% |
| **1.800** | **55,6%** | **68,1%** |
| 3.600 | 33,9% | 83,2% |

Essa tabela é da base toda, só como referência: ela inclui quem já desligou a renovação, que não recebe contato.

### O corte no público que recebe contato

Medido como a regra filtra a base de 30/09 ([`corte_contatavel.csv`](../../saidas/modelo/corte_contatavel.csv), gerado por `src/modelo/corte_contatavel.py`):

| Público no teste | Assinantes | Saída em 60 dias | Lift | Recall no público | Score mínimo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mensal com renovação ligada | 5.511 | 11,1% | 1,00 | 100% | |
| **1.500 maiores scores (WhatsApp)** | **1.500** | **18,7%** | **1,69** | **45,9%** | **20,0%** |
| Demais (push e e-mail) | 4.011 | 8,3% | 0,74 | 54,1% | |
| Anual que renova em 30 a 60 dias | 466 | 15,5% | 1,00 | 100% | |
| **Score de 10% ou mais (piloto do CS)** | **236** | **25,0%** | **1,62** | **81,9%** | **10,0%** |

O **threshold do WhatsApp** é, portanto, "score de cerca de 20% ou mais, os 1.500 maiores do mensal com renovação ligada"; o do CS é score de 10% ou mais. A AUC nesse público é 0,66, e é ela que vale para a decisão; o 0,926 da base toda é puxado por quem já desligou a renovação.

![Precisão e recall por corte](../../saidas/modelo/corte_precisao_recall.png)

![Curvas ROC e de precisão e recall](../../saidas/modelo/curvas_roc_pr.png)

O corte vem da capacidade do mês (1.500 WhatsApp e 300 CS). Um corte menor parece melhor pela precisão, mas escolhe quase só quem já desligou a renovação. Como um contato por WhatsApp custa R$ 0,40, deixar passar quem sairia custa mais que contatar quem ficaria. No anual a conta se inverte, porque a mensagem pode lembrar a pessoa de cancelar.

## Score de 30/09 e regra de contato (validada em 17/12/2026)

O modelo prevê cerca de 1.440 saídas até 29/11, pela taxa observada no teste. A regra separa o risco da chance de a mensagem ajudar:

| Público | Decisão | Pessoas | Custo do contato |
| --- | --- | ---: | ---: |
| Mensal, renovação ligada, maiores riscos | WhatsApp com o desafio do perfil | 1.500 | R$ 600,00 |
| Mensal, renovação ligada, demais | Push e e-mail com o desafio do perfil | 4.013 | R$ 40,13 |
| Anual, renova em 30 a 60 dias, score de 10% ou mais | Piloto com o CS: plano personalizado ou pausa | 108 | R$ 1.944,00 |
| Sorteados dos dois públicos acima | Controle, sem contato | 702 | |
| Renovação já desligada | Não contatar | 2.250 | |
| Demais anuais | Não contatar | 6.180 | |
| **Total** | | **14.753** | **R$ 2.584,13** |

O desafio do perfil segue a decisão D4 (`Diario_Decisoes.md`): ao ar livre para Frequentes e Esporádicos ao ar livre (2.445 mensais), em casa ou na academia para Treino em ambiente fechado (2.023), boas-vindas para Novos (1.043) e recomeço para Sem treino (2). A persona é a de 30/09: o K-Means de 01/09 aplicado a agosto e setembro (`src/segmentacao/classificar_3009.py`); dos 1.148 que entraram em setembro, 1.133 caem em Novos.

Os valores ficam em [`regra_contato.json`](../../src/modelo/regra_contato.json) e podem mudar sem retreinar o modelo.

**Para Negócios validar:**
1. **Quem já desligou a renovação.** As personas (item 3.4) propõem contato do CS; o uplift mostra que a mensagem não mudou a saída. A regra segue o uplift.
2. **Oferta e canal.** O efeito medido em agosto foi por push e e-mail. No WhatsApp e no CS ele ainda é hipótese.
3. **Piloto do anual.** Com 108 pessoas em cada grupo, só aparece um efeito grande. É um teste exploratório.
4. **Novos de setembro** (1.148) seguem a regra do plano deles; com a classificação de 30/09, quase todos são Novos e recebem a mensagem de boas-vindas.

## Limites

- A campanha de 10/08 caiu dentro da janela de teste. No controle, sem mensagem, a AUC é de 0,902.
- O modelo aprendeu com um único período (junho e julho). A saída do mensal caiu de 20,8% no treino para 14,7% no teste; vale treinar de novo a cada trimestre.
- Score baixo no anual longe da renovação quer dizer "não sai em 60 dias", e não "está satisfeito". Há 1.549 anuais com a renovação já desligada que vencem depois dessa janela.
- Os mapas de calor, os posts e o texto dos chamados não entraram. O objetivo 5 do case, que mede o ganho dessas fontes, fica em aberto. Do texto, só o objetivo declarado entrou, pela classificação do item 3.2.
- Cobrança recusada entra no modelo com o sinal trocado: o peso reduz o risco, mas, entre os mensais com renovação ligada, quem teve recusa saiu mais (19,6% contra 10,7% no teste). Há só 238 casos no treino. Por isso, não deve ser usada para explicar o risco de ninguém nem no simulador do app. Vale rever a variável no próximo treino.
- Idade e objetivo entram no modelo com peso pequeno, mas não aparecem como motivo nem devem ir para a mensagem.

## Como reproduzir

```
python src/modelo/base.py       # base dos três retratos
python src/modelo/treinar.py    # treino, comparação e métricas
python src/segmentacao/classificar_3009.py   # persona de 30/09 (depois de kmeans_3_3.py)
python src/modelo/pontuar.py    # score de 30/09 e regra de contato
python src/modelo/corte_referencia.py; python src/modelo/corte_contatavel.py   # cortes
python src/modelo/graficos.py   # gráficos da avaliação
python -m unittest discover -s tests
```

Resultados agregados em [`saidas/modelo`](../../saidas/modelo/). As listas por assinante ficam em `dados/processados/modelo/`, fora do Git.
