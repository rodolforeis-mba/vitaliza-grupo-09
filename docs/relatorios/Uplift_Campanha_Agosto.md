# A campanha de 10/08 funcionou? (uplift por intenção de tratar)

Este relatório mede o efeito da campanha de retenção de 10/08/2026 sobre a saída de assinantes. A comparação é entre cada grupo sorteado e o controle, que foi sorteado para não receber nada. Cada pessoa conta no grupo do sorteio, mesmo que não tenha aberto a mensagem (intenção de tratar, ITT). Nenhuma informação posterior a 30/09/2026 entra na conta.

Script: [`src/campanha/uplift_campanha.py`](../../src/campanha/uplift_campanha.py). Tabelas: [`saidas/campanha/`](../../saidas/campanha/).

## Em resumo

- **A campanha segurou assinantes do plano mensal.** O cupom reduziu a saída em 5,6 pp (de 14,6% para 8,9%) e o desafio, em 3,5 pp. O conteúdo não teve efeito claro.
- **No plano anual, a mensagem não reduziu a saída e acordou quem estava quieto.** Com cupom, 9,8% desligaram a renovação automática, contra 6,3% no controle (+3,5 pp). Com conteúdo, foram 8,6% (+2,3 pp). Esse é o grupo "não acordar" do case, medido no sorteio.
- **Quem já tinha desligado a renovação antes do envio não foi recuperado.** Cerca de 29% dessas pessoas saíram, com ou sem mensagem. Para quem ainda estava com a renovação ligada, os três grupos reduziram a saída.
- **Para o ROI, o desafio é a aposta mais barata:** custa R$ 0,01 por contato. O cupom só compensa se poucos o usarem: o arquivo não mostra o resgate, então o custo do cupom é premissa.

## Como foi feito

| Etapa | Linhas |
| --- | ---: |
| Sorteados na campanha (controle 3.579 · desafio 3.515 · cupom 3.472 · conteúdo 3.554) | 14.120 |
| Eventos de assinatura dos sorteados | 98.760 |
| Sorteados com plano e canal pelo último início ou renovação antes do envio | 14.079 + 41 pelo retrato |
| Saídas efetivas de 10/08 a 30/09 (`assinatura_expirada`), 33 delas no próprio 10/08 | 1.258 |
| Conferência com `data_fim` do retrato no mesmo intervalo | 1.258, sem diferença |
| Desligaram a renovação automática depois do envio (10/08, 10h) e até 30/09 | 1.158 |

**O sorteio equilibrou os grupos.** Plano mensal, canal pela loja, tempo de casa e renovação já desligada no envio variam menos de 1,5 ponto entre os quatro grupos ([`balanceamento.csv`](../../saidas/campanha/balanceamento.csv)).

| Grupo | Mensal | Loja | Tempo mediano (dias) | Renovação desligada no envio |
| --- | ---: | ---: | ---: | ---: |
| Controle | 40,2% | 70,3% | 278 | 16,6% |
| Desafio | 41,4% | 70,3% | 274 | 16,8% |
| Cupom | 40,9% | 70,5% | 282 | 16,5% |
| Conteúdo | 41,2% | 69,1% | 267 | 16,8% |

**Dois desfechos, ambos até 30/09:**
- **Saída efetiva:** a assinatura expirou entre 10/08 e 30/09, uma janela de 51 dias.
- **Intenção de sair:** a pessoa desligou a renovação automática depois do envio. É o sinal que aparece no anual, que quase não renova nessa janela.

O intervalo é de 95%, e o p-valor está corrigido pelo método de Holm para as três comparações com o controle. Os cortes por plano e canal são exploratórios e têm amostras menores.

## Resultados

### Saída efetiva (negativo = menos saída que o controle)

| Corte | Controle | Desafio | Cupom | Conteúdo |
| --- | ---: | ---: | ---: | ---: |
| Todos | 9,8% | −1,1 pp (−2,5 a 0,2) | **−1,9 pp (−3,2 a −0,6)** | −0,7 pp (−2,1 a 0,7) |
| Mensal | 14,6% | **−3,5 pp (−5,9 a −1,0)** | **−5,6 pp (−8,0 a −3,3)** | −1,0 pp (−3,6 a 1,5) |
| Anual | 6,6% | +0,4 pp (−1,2 a 1,9) | +0,6 pp (−1,0 a 2,1) | −0,6 pp (−2,0 a 0,9) |
| Loja | 9,0% | −0,8 pp (−2,3 a 0,8) | −1,3 pp (−2,9 a 0,2) | +0,1 pp (−1,5 a 1,7) |
| Site | 11,9% | −2,0 pp (−4,6 a 0,7) | **−3,3 pp (−5,8 a −0,7)** | −2,5 pp (−5,1 a 0,1) |

Em negrito, os intervalos que não cruzam o zero. Sem os 33 que expiraram em 10/08, o resultado geral quase não muda (cupom −1,9 pp, de −3,2 a −0,5).

### Intenção de sair: desligou a renovação depois do envio

| Corte | Controle | Desafio | Cupom | Conteúdo |
| --- | ---: | ---: | ---: | ---: |
| Todos | 9,1% | **−2,4 pp (−3,7 a −1,1)** | −1,0 pp (−2,3 a 0,4) | −0,3 pp (−1,6 a 1,0) |
| Mensal | 13,3% | **−6,0 pp (−8,2 a −3,8)** | **−7,5 pp (−9,6 a −5,4)** | **−4,1 pp (−6,4 a −1,8)** |
| Anual | 6,3% | 0,0 pp (−1,5 a 1,5) | **+3,5 pp (+1,8 a +5,1)** | **+2,3 pp (+0,7 a +3,8)** |

No anual, o efeito aparece tanto na loja quanto no site (cupom: +3,5 pp e +3,4 pp).

### Quem já tinha decidido sair

| Renovação no envio | Controle (saída) | Desafio | Cupom | Conteúdo |
| --- | ---: | ---: | ---: | ---: |
| Ligada (83%) | 6,1% | **−2,1 pp** | **−2,7 pp** | **−1,5 pp** |
| Já desligada (17%) | 28,6% | +3,2 pp (ns) | +2,3 pp (ns) | +3,0 pp (ns) |

Na tipologia de Siegel, quem já desligou a renovação se comporta como "causa perdida": sai com ou sem mensagem. Quem está com a renovação ligada inclui os persuadíveis.

## O que isso muda no plano

| Segmento | Leitura | Ação sugerida para o deck |
| --- | --- | --- |
| Mensal com renovação ligada | Persuadível: desafio e cupom funcionam | Tratar, com o desafio como padrão |
| Anual | Não reduz a saída; cupom e conteúdo aumentam o desligamento | "Não acordar": sem push nem cupom fora da janela de renovação |
| Renovação já desligada | Causa perdida nesta campanha | Contato barato, no máximo; testar outra abordagem antes de gastar |

**Tradução para o ROI** ([`custo_por_saida_evitada.csv`](../../saidas/campanha/custo_por_saida_evitada.csv)). O valor de um cliente retido é a premissa da Aula 9: R$ 89,16, ou R$ 29,72 de margem × 3 meses.

| Mensal | Saídas evitadas por 1.000 contatos | Custo por contato | Custo por saída evitada |
| --- | ---: | ---: | ---: |
| Desafio | 34,6 | R$ 0,01 (e-mail; push sem custo) | R$ 0,29 |
| Cupom, se todos usarem | 56,4 | R$ 35,92 | R$ 637 |

- **O cupom só se paga se pouca gente o usar.** O ganho do cupom no mensal é de 56,4 × R$ 89,16 ÷ 1.000 = R$ 5,03 por contato. Isso cobre o custo só se até cerca de 14% do grupo usar o desconto. Contra o desafio, o ganho a mais é de 2,2 pp, que só compensa com uso de até cerca de 5%. Essa diferença entre cupom e desafio não foi testada: os dois intervalos se sobrepõem.
- **O arquivo não registra o uso do cupom.** Nenhuma das 2.435 cobranças aprovadas do grupo cupom entre 10/08 e 30/09 veio com 30% de desconto. Ou ninguém usou o cupom, ou o desconto não chega a `pagamentos.csv`. A taxa de uso fica como premissa do grupo.

## Limites

- **A janela é de 51 dias.** O cupom dura 3 meses e o desafio, 6 semanas. Parte do efeito pode ser só um adiamento da saída para depois de 30/09, o que este dado não mostra.
- **No anual, o desligamento ainda não virou saída.** A saída só acontece na renovação. O aumento de desligamentos é um sinal de perda futura, não uma perda medida.
- **O canal da campanha foi push e e-mail.** Supor o mesmo efeito por WhatsApp ou CS é premissa.
- **O ITT dilui o efeito.** Cerca de 31% abriram o push e 15% clicaram. O efeito em quem leu é maior, mas o número útil para o CRM é o do ITT.
- **Os cortes exploratórios não têm correção para tantas comparações.** Servem para gerar hipóteses, não para provar.

Decisões de limpeza e regras registradas em [`decisoes.md`](../../decisoes.md).
