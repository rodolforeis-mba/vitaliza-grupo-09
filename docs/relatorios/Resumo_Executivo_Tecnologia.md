# Resumo executivo de Tecnologia: do dado à ação

Como os modelos viram uma mensagem para quem tem risco de sair. Dados até 30/09/2026; números da base de 30/09 e do teste de 31/07. Os detalhes estão em [`Modelo_Preditivo.md`](Modelo_Preditivo.md), [`Segmentacao_KMeans_3_3.md`](Segmentacao_KMeans_3_3.md) e [`App_Mensagens.md`](App_Mensagens.md).

## 1. Quem são os assinantes

Os 14.753 pagantes de 30/09 formam cinco grupos. Eles foram separados por quanto treinam, onde treinam e há quanto tempo assinam (K-Means, item 3.3):

| Grupo | Assinantes | Como é |
| --- | ---: | --- |
| Treino em ambiente fechado | 4.882 | Treina com regularidade, quase sempre em academia ou em casa |
| Frequentes ao ar livre | 4.506 | Treina muito, sobretudo corrida, pedal e caminhada |
| Esporádicos ao ar livre | 2.399 | Treina ao ar livre de vez em quando; três em cada quatro têm plano anual |
| Novos | 1.893 | Assina há poucas semanas; inclui quem entrou em setembro |
| Sem treino | 1.073 | Não registrou treino em agosto e setembro; quase todos com plano anual |

O grupo define **o que oferecer**: um desafio que combina com o treino da pessoa.

## 2. Quem vai sair

Um modelo de regressão logística dá a cada assinante uma chance de sair nos próximos 60 dias (o score). Ele foi treinado com o retrato de 31/05 e testado no de 31/07, sem ver o futuro.

- **Na base toda, o modelo parece quase perfeito** (AUC de 0,93, numa escala em que 0,5 é o acaso). Isso acontece porque quem já desligou a renovação automática é fácil de prever.
- **Onde a ação importa, ele é modesto.** Entre os mensais com a renovação ligada, os 1.500 que o modelo aponta saíram 18,7%, contra 11,1% do grupo todo. O modelo acerta 1,7 vez mais que escolher ao acaso.
- **O que mais pesa é o contrato:** o plano, o momento da renovação e se a renovação já foi desligada. A frequência de treino ajuda pouco.

![Precisão e recall por corte](../../saidas/modelo/corte_precisao_recall.png)

## 3. Onde agir e onde não agir

O score diz onde está o risco; o contrato diz se uma mensagem ainda pode mudar a decisão.

| Situação | Pessoas | Decisão | Por quê |
| --- | ---: | --- | --- |
| Mensal, renovação ligada, maior score | 1.500 | WhatsApp | A mensagem reduziu a saída do mensal em agosto (−3,5 pp) |
| Mensal, renovação ligada, demais | 4.013 | Push e e-mail | O mesmo efeito, com canal barato |
| Anual a 30–60 dias da renovação, score ≥ 10% | 108 | Piloto com o CS | Efeito ainda não medido no anual |
| Renovação já desligada | 2.250 | Não contatar | Saem com ou sem mensagem (28,6% na campanha) |
| Demais anuais | 6.180 | Não contatar | Fora da renovação, quase ninguém sai; o contato pode lembrar de cancelar |

Os 702 restantes são o grupo de controle: são sorteados para não receber contato e medir o efeito.

## 4. A ação

O app (`src/app/app.py`) leva o score até a mensagem:

1. **Score e decisão:** o app mostra o risco, os motivos e a decisão da regra acima.
2. **Mensagem da IA:** monta um pedido com o grupo, a faixa e o score de risco, o plano, o uso recente e a oferta. Nenhum dado de identificação vai no pedido.
3. **Conferência automática:** tamanho por canal, oferta certa e termos proibidos. Uma variante reprovada é refeita uma vez.
4. **Revisão humana:** o app não envia nada; a equipe aprova o texto antes do envio.

Exemplo (pessoa fictícia A-003, Esporádicos ao ar livre, mensal, risco alto, WhatsApp):

> Que tal um passo pequeno esta semana? O desafio ao ar livre tem 6 semanas de corrida, pedal ou caminhada, no seu ritmo. Abra o app e escolha o primeiro treino.

## 5. Como saber se funcionou

- **Grupo de controle:** 10% do mensal e metade do piloto do anual ficam sem contato, sorteados.
- **Semana 6:** entrada no desafio e desligamento da renovação, tratado contra controle.
- **Semana 10:** retenção em 60 dias do mensal com renovação ligada. O controle deve ficar perto de 88,9%; a meta do tratado é 92,4% no cenário base.
- **Retreino:** a cada novo retrato de 60 dias, com a saída observada. Se a AUC no mensal cair abaixo de 0,60, o corte é revisto.

## 6. Limites

- O score fica acima da saída real no mensal. Por isso ele serve para ordenar quem contatar, e o volume esperado usa a taxa observada.
- O efeito no WhatsApp, o desafio por perfil e o piloto do anual ainda não foram medidos: são premissas a testar.
- As mensagens da demonstração foram geradas antes e salvas, porque o professor de Tecnologia, Prof. Cesar, dispensou a chamada à API nesta entrega.
