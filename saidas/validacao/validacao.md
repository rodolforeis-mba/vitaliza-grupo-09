# Validação · números de base, churn, campanha e receita

Gerado por `src/validacao/recalculo_valores.py` em 28/11/2026, a partir de `dados/brutos/` (só números agregados). Cada número é recalculado dos arquivos originais e conferido contra a fonte oficial (enunciado ou dicionário) ou contra o valor que o grupo já publicou.

**Resultado:** as 21 verificações de chaves e relações estão ok. Dos 38 valores, 37 conferem exatamente e 1 tem ressalva explicada (base da campanha, 2 assinaturas). Os scripts das etapas 2 e 3 também foram rodados de novo neste computador. O K-Means reproduz os tamanhos, o churn por cluster e a inércia de 34.532, e o arquivo de aniversariantes saiu idêntico ao publicado.

## Regras usadas

| Conceito | Regra |
| --- | --- |
| Pagante | `plano_atual` mensal ou anual; as 60 cortesias (`interno`) ficam fora |
| Ativo no início do mês M | início antes de M e sem fim antes de M |
| Ativo em 30/09 | início antes de 01/10 e sem fim antes de 01/10 |
| Pagante na campanha (10/08, às 10h) | início até 10/08 e fim em 10/08 ou depois |
| Churn mensal | perdas no mês ÷ ativos no início do mês (definição do enunciado) |
| Fuso | lojas (com "Z") convertidas para Brasília (−3h); o site já está em Brasília |
| Receita bruta | cobranças `aprovado` de setembro (Brasília), sem as repetições técnicas (mesma conta, instante, método e valor) |
| Receita líquida | bruta × (1 − taxa): lojas 15%, cartão 3,5%, Pix 0,99% (seção 03 do enunciado); conta em `Decimal`, arredondada só no total |

## Chaves e relações (`validacao_chaves.csv`)

- Não há identificador repetido em usuários, assinaturas, pagamentos, campanha ou pesquisa. Cada conta tem no máximo uma assinatura nesta extração.
- Nenhum `user_id` de assinaturas, eventos, pagamentos, campanha ou pesquisa fica sem conta em `usuarios.csv`.
- Todo evento com plano preenchido, toda cobrança, toda linha da campanha e toda resposta da pesquisa têm assinatura.
- Há 6.734 eventos `renovacao_automatica_desligada` sem plano e sem assinatura. Todos são de contas que estavam no teste grátis (têm `trial_iniciado`) e nunca assinaram, então não são erro.
- Os 17.830 fins de assinatura desde 01/07/2024 têm um evento `assinatura_expirada` no mesmo dia de Brasília, e vice-versa. A junção fins × eventos não multiplicou linhas (17.830 → 17.830).
- Para todas as assinaturas, o canal no retrato de 01/10 é o mesmo do último início ou renovação no log.
- As cortesias não têm nenhuma cobrança.

## Valores (`valores_recalculados.csv`)

| Bloco | Indicador | Referência | Recalculado |
| --- | --- | ---: | ---: |
| Base | Pagantes ativos em 30/09/2026 | 14.753 | 14.753 |
| Base | Plano anual / mensal | 57% / 43% | 57% / 43% |
| Base | App Store / Google Play / cartão / Pix | 36,6 / 33,6 / 20,3 / 9,5% | 36,6 / 33,6 / 20,3 / 9,5% |
| Base | Ativos em 01/01/2025 · em 01/09/2026 | 8.540 · 14.319 | 8.540 · 14.319 |
| Churn | Média mensal 2025 · jan-set 2026 | 5,6% · 6,6% | 5,6% · 6,6% |
| Churn | Abril/2026 | 1.154 / 14.237 = 8,1% | 1.154 / 14.237 = 8,1% |
| Churn | Agosto · setembro/2026 | 5,9% · 5,0% | 5,9% · 5,0% |
| Saídas | Terminadas jun-set/2026 (loja · site) | 3.389 (2.271 · 1.118) | 3.389 (2.271 · 1.118) |
| Saídas | Delas, contas que responderam à pesquisa | 353 | 353 |
| Pesquisa | Respostas · contas · respostas de ativos em 30/09 | 643 · 641 · 289 | 643 · 641 · 289 |
| Campanha | Linhas da campanha que eram pagantes em 10/08 | 14.120 | 14.120 |
| Campanha | Pagantes em 10/08 pelo retrato | 14.120 | **14.122 (ressalva)** |
| Receita set | Aprovações registradas (7.176 cobranças) | R$ 499.402,40 | R$ 499.402,40 |
| Receita set | Repetições técnicas | 93 · R$ 6.830,70 | 93 · R$ 6.830,70 |
| Receita set | **Bruta sem repetições** | R$ 492.571,70 | R$ 492.571,70 |
| Receita set | **Líquida após taxas** | R$ 436.442 (aula) | **R$ 436.442,35** |
| Receita set | Líquido de R$ 39,90 (loja · cartão · Pix) e de R$ 299,90 (loja) | 33,92 · 38,50 · 39,50 · 254,92 | 33,92 · 38,50 · 39,50 · 254,92 |

### Receita de setembro por método (`receita_setembro_por_metodo.csv`)

| Método | Cobranças | Bruto | Taxa | Líquido |
| --- | ---: | ---: | ---: | ---: |
| App Store | 2.652 | R$ 184.854,80 | 15% | R$ 157.126,58 |
| Google Play | 2.316 | R$ 163.668,40 | 15% | R$ 139.118,14 |
| Cartão | 1.350 | R$ 96.605,00 | 3,5% | R$ 93.223,82 |
| Pix Automático | 765 | R$ 47.443,50 | 0,99% | R$ 46.973,81 |
| **Total** | **7.083** | **R$ 492.571,70** | | **R$ 436.442,35** |

As taxas retidas somam R$ 56.129,35: lojas R$ 52.278,48, cartão R$ 3.381,18 e Pix R$ 469,69.

## Ressalvas

1. **Base da campanha: 14.122 pelo retrato, contra 14.120 sorteados.** As 14.120 contas da campanha são todas pagantes em 10/08 pela regra acima. Sobram 2 assinaturas mensais (uma do Google Play, outra do cartão) que expiraram em 10/08 e não estão no arquivo da campanha. O horário não explica a ausência: outras assinaturas que expiraram antes delas, no mesmo dia, foram sorteadas. Elas são as únicas que terminaram em 10/08 por falha de pagamento, depois de um período de carência. As 33 sorteadas que terminaram no mesmo dia tinham desligado a renovação. A hipótese provável é que o CRM tirou do sorteio quem estava perdendo a assinatura por cobrança recusada. Com só 2 casos, porém, isso não está provado. Tirar todos que estavam em carência não reproduz o sorteio: removeria 16 assinaturas, e 15 delas estão na campanha. A diferença é de 0,01% e não altera a análise da campanha, que usa as 14.120 linhas do arquivo.
2. **Estornos e chargebacks não estão no líquido.** Setembro teve 18 devoluções (15 chargebacks e 3 estornos, −R$ 3.058,20). O líquido de R$ 436.442,35 segue a referência da aula e não as desconta. Descontadas, ele cairia para R$ 433.384,15.
3. **Regime de caixa.** A receita é a cobrança aprovada no mês, não a receita reconhecida por competência. Uma anuidade cobrada em setembro entra inteira em setembro.
4. **Churn pelo retrato.** A série usa `inicio` e `data_fim` de `assinaturas.csv`. São datas fixas, e cada fim tem o seu `assinatura_expirada` no log de eventos. A coluna `eventos_assinatura_expirada` de `serie_churn_mensal.csv` inclui as assinaturas que começaram e terminaram no mesmo mês, por isso é um pouco maior que as perdas.
