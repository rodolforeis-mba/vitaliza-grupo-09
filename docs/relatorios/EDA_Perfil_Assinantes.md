# Quem são os assinantes da Vitaliza (item 3.2)

Este relatório descreve os **14.319 assinantes pagantes em 01/09/2026**, antes de formar grupos. O comportamento é o de julho e agosto. A saída de setembro não entra em nenhuma conta.

## Em resumo

- **O perfil cadastral não explica o treino.** Idade, sexo, região e canal de aquisição quase não mudam a atividade.
- **O plano explica quem fica sem treinar.** São 13,3% no anual e 0,2% no mensal.
- **O painel do BI não serve para medir treino de quem usa relógio.** Ele deixa de contar a maior parte.
- **Para os grupos, recomendamos três medidas:** treinos válidos, parcela ao ar livre e tempo de assinatura.

## Quem são

![Perfil dos assinantes](../../saidas/eda/perfil_assinantes/perfil.png)

Seis em cada dez têm entre 35 e 54 anos, e dois terços moram no Sudeste. O plano anual tem 58,4% da base. A idade falta para 848 pessoas (5,9%) e o sexo, para 680 (4,7%).

Na etapa 1, os grupos foram comparados só por uso. Este retrato mostra que o cadastro serve para descrever um grupo, mas não para formá-lo: a mediana de treinos fica entre 15 e 16 em todas as regiões, e o percentual sem treino varia de 7,7% a 8,3%.

## O que buscam

![Objetivos declarados](../../saidas/eda/perfil_assinantes/objetivo.png)

Saúde (18,0%) e performance (14,7%) são os objetivos mais citados. Três em cada dez assinantes não deram uma resposta útil, como "ok", "asdf" ou campo vazio.

![Objetivo e lugar do treino](../../saidas/eda/perfil_assinantes/objetivo_ar_livre.png)

O objetivo acompanha o lugar do treino. Quem busca performance faz 80% dos treinos ao ar livre; quem busca cuidar da mente, 21%. Quem citou só um evento pessoal (383 pessoas) também treina mais em ambiente fechado.

![Meta e treinos](../../saidas/eda/perfil_assinantes/meta_treinos.png)

A meta declarada no cadastro acompanha o treino real: a mediana vai de 9 treinos em dois meses, para quem pretendia treinar uma vez por semana, a 40, para quem pretendia treinar todos os dias. Mesmo assim, quem pretendia treinar todos os dias (62 no período) cumpriu cerca de dois terços da meta.

## Como treinam

![Atividade por plano e tempo](../../saidas/eda/perfil_assinantes/inatividade.png)

1.127 assinantes (7,9%) não treinaram em julho e agosto, e 1.114 deles estão no plano anual. No anual, o percentual sobe depois de três meses de assinatura e fica entre 15% e 16% a partir de seis meses. **Isto não prova que o plano cause a parada:** quem para de treinar no mensal pode já ter cancelado e saído desta base.

![Comparação das fontes](../../saidas/eda/perfil_assinantes/fontes_treino.png)

Sem relógio, as duas fontes concordam: mediana de 17 treinos. Com Garmin, o BI mostra 3 e o registro, 17. Com Apple Watch, 5 e 18. Usar o BI faria parecer inativo quem treina com relógio.

## Quais medidas usar para formar os grupos

![Correlações](../../saidas/eda/perfil_assinantes/correlacao.png)

As quatro medidas do BI têm correlação de 0,95 ou mais entre si, e treinos e minutos válidos, de 0,97. Usar várias delas daria peso repetido à frequência.

![Distribuições](../../saidas/eda/perfil_assinantes/distribuicoes.png)

A parcela ao ar livre tem dois picos, perto de 0,15 e de 0,85: a base se divide entre quem treina fora e quem treina em ambiente fechado. Treinos e tempo de assinatura têm poucos valores muito altos, que podem distorcer os grupos.

| Medida | Decisão proposta | Motivo |
| --- | --- | --- |
| Treinos válidos | **Usar**, com raiz quadrada | Mede a frequência com a fonte correta. A raiz reduz a assimetria de 0,97 para −0,32; o logaritmo exagera (−1,01) |
| Parcela ao ar livre | **Usar** | Não tem correlação com a frequência (−0,06) e separa dois modos de treinar |
| Tempo de assinatura | **Usar**, com logaritmo | Não tem correlação com o treino (0,00). A assimetria cai de 2,12 para −0,87 |
| Minutos, dias ativos, sessões | Não usar | Repetem a frequência |
| Tendência entre julho e agosto | Só descrever | Falta para 2.594 pessoas (18%), principalmente novos assinantes |
| Plano, idade, sexo, região, canal | Só descrever | São descrições do grupo, não comportamento |
| Objetivo e meta de dias | Só descrever | Faltam para 30% e 10%. Devem orientar a mensagem de cada grupo |
| Relógio | Só descrever | Depois da correção da fonte, quase não muda a atividade |

**Quem não treinou (1.127) deve formar um grupo à parte, antes do K-Means.** Essas pessoas não têm parcela ao ar livre, e preencher com zero as confundiria com quem só treina em ambiente fechado.

As três medidas foram adotadas na revisão do item 3.3 e aprovadas pela Gabriela Bueno no PR #4. O K-Means usa treinos válidos, parcela ao ar livre e tempo de assinatura; quem não treinou permanece em grupo separado.

## Limites

- Cadastro e relógio são um retrato de 01/10. Não dá para saber se eram iguais em 01/09.
- 1.966 pessoas não estiveram ativas em todos os dias de julho e agosto, então têm menos tempo para treinar. Por isso os novos parecem treinar menos.
- O objetivo é o que a pessoa escreveu no cadastro e pode ter mudado.
- São associações, não causas.

Os números vêm das tabelas em [saidas/eda/perfil_assinantes](../../saidas/eda/perfil_assinantes/). A limpeza está em [decisoes.md](../../decisoes.md).
