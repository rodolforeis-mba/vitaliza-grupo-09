# Premissas de custo do ROI (Plano de Intervenção, semana 10)

Números do enunciado (seção 03, Premissas de negócio), mais o custo de IA pela tabela do provedor, como o enunciado pede. Valem para novembro e dezembro de 2026. Complementam o ROI do uplift (`docs/relatorios/Uplift_Campanha_Agosto.md`, PR #5).

## 1. Canais de contato

| Canal | Custo por contato | Teto mensal | Custo com o teto todo usado | Alcance |
| --- | ---: | ---: | ---: | --- |
| Push | desprezível | 1 por assinante por semana | R$ 0 | toda a base |
| E-mail | R$ 0,01 | sem limite prático | R$ 147,53 para os 14.753 pagantes | toda a base |
| WhatsApp | R$ 0,40 | **1.500 mensagens** | **R$ 600** | cerca de 1 em cada 10 pagantes |
| CS (ligação ou chat ativo) | R$ 18,00 | **300 atendimentos** | **R$ 5.400** | cerca de 1 em cada 50 pagantes |

Nos dois canais com teto, o limite pesa mais que o custo: cada contato dado a quem não precisava é um contato a menos para quem precisava.

## 2. Ofertas

| Oferta | Plano | Custo |
| --- | --- | ---: |
| 30% de desconto por 3 meses | mensal | R$ 11,97 por mês, R$ 35,91 no total |
| 1 mês grátis no fim do ciclo | anual | R$ 25,00 de receita abatida |
| Pausa de até 60 dias | qualquer | receita adiada, sem perda direta |
| Plano de treino ou conteúdo personalizado (desafio) | qualquer | sem custo direto |

## 3. IA generativa: Claude Haiku 5.5

| Item | Valor | Fonte |
| --- | ---: | --- |
| Entrada | US$ 0,10 por milhão de tokens | Tabela de preços da API da Anthropic, consultada em 12/12/2026 (prompts de até 100 mil tokens) |
| Saída | US$ 0,50 por milhão de tokens | idem |
| Lote (Batch API) | 50% de desconto | idem |
| Câmbio | R$ 5,71 por US$ | dólar comercial em 09/12/2026 |
| Tokens por mensagem (premissa) | 1.500 de entrada + 250 de saída | instrução, segmento, score de risco e variáveis do cliente; mensagem curta |
| **Custo por mensagem** | **US$ 0,000275 ≈ R$ 0,0016** | cálculo |

| Volume mensal | Custo de IA |
| --- | ---: |
| 1.500 mensagens (teto do WhatsApp) | R$ 2,36 |
| 14.753 mensagens (uma por pagante) | R$ 23,17 |
| 44.259 mensagens (três versões por pagante, para teste A/B) | R$ 69,50 |

O custo de IA é menos de 0,2% do orçamento, mesmo gerando três versões para toda a base. A premissa de tokens pode dobrar sem mudar a conclusão. Atenção: acima de 100 mil tokens por prompt, o preço sobe cinco vezes; prompts por cliente ficam muito abaixo disso.

## 4. Orçamento

O orçamento de CRM é de **R$ 40.000 por mês**, já contando os descontos e o custo de IA.

| Uso | R$ por mês |
| --- | ---: |
| WhatsApp no teto | 600,00 |
| CS no teto | 5.400,00 |
| E-mail para toda a base | 147,53 |
| IA, uma mensagem por pagante | 23,17 |
| **Canais e IA** | **6.170,70** |
| **Sobra para ofertas** | **33.829,30** |

A sobra paga, por exemplo, cerca de 2.826 mensalidades com desconto ativas por mês. Como cada cupom dura 3 meses, isso equivale a cerca de 942 cupons novos por mês em regime, ou 1.353 meses grátis do anual. **O orçamento não é a restrição principal: os tetos de WhatsApp e CS são.**

## 5. Comparação com o ROI do PR #5

O ROI do Gabriel usa o efeito medido na campanha (push e e-mail) e o valor de um cliente retido da Aula 9: R$ 89,16, ou R$ 29,72 de margem × 3 meses (R$ 33,92 líquidos da loja − R$ 4,20 de custo de servir).

| Ponto | ROI do PR #5 | Com estas premissas |
| --- | --- | --- |
| Custo do desafio por saída evitada (mensal) | R$ 0,29 (e-mail) | R$ 0,33 com a IA; R$ 11,62 por WhatsApp\*; **R$ 520,73 por CS\*** |
| Cupom mensal por saída evitada | R$ 637, se todos usarem | igual: o custo da IA não muda a conta |
| Custo de IA | não incluído | R$ 0,0016 por mensagem; desprezível, mas a rubrica pede que conste |
| Canais WhatsApp e CS | não incluídos | incluídos, com custo e teto |
| Orçamento de R$ 40 mil | não incluído | canais e IA usam R$ 6,2 mil; sobram R$ 33,8 mil para ofertas |
| Valor retido do anual | não calculado | R$ 204,52 de margem em 12 meses (R$ 254,92 − 12 × R$ 4,20) |

\*Premissa: aplica ao WhatsApp e ao CS o efeito medido por push e e-mail na campanha de agosto. O efeito real desses canais não foi medido.

### Uplift mínimo para cada canal se pagar

É o efeito que o contato precisa ter para cobrir o próprio custo: custo do contato ÷ valor retido. Nas colunas com oferta, assume-se resgate integral e soma-se o custo da oferta ao contato; para resgate parcial, multiplicar o custo da oferta pela proporção de resgate e recalcular.

| Canal | Mensal (R$ 89,16) | Mensal com cupom | Anual (R$ 204,52) | Anual com 1 mês grátis |
| --- | ---: | ---: | ---: | ---: |
| Push ou e-mail | 0,01 pp | 40,3 pp | 0,01 pp | 12,2 pp |
| WhatsApp | 0,45 pp | 40,7 pp | 0,20 pp | 12,4 pp |
| CS | **20,2 pp** | 60,5 pp | **8,8 pp** | 21,0 pp |

### O que isso muda no plano

1. **Desafio no mensal apresenta retorno potencial nos canais digitais.** O efeito medido (−3,5 pp) supera o mínimo de push e e-mail; para WhatsApp, o retorno é apenas um cenário condicionado à reprodução do efeito.
2. **CS no mensal não se paga no cenário simulado.** Precisaria de 20,2 pp de efeito; o efeito específico de CS não foi medido.
3. **CS no anual entra como teste, não como premissa de ganho.** Ele precisaria de 8,8 pp de efeito (21 pp com o 1 mês grátis), e a única evidência que temos vai na direção contrária: na campanha de agosto, nenhuma mensagem reduziu a saída do anual, e cupom (+3,5 pp) e conteúdo (+2,3 pp) aumentaram o desligamento da renovação. Quem já desligou a renovação sai em cerca de 29% dos casos, com ou sem mensagem. Desenho proposto para o teste:
   - **Público:** anuais com renovação ligada, score de risco acima de corte previamente validado e aniversário nos próximos 30 a 60 dias; definir o corte antes do sorteio, sem usar resultados futuros.
   - **Oferta:** plano personalizado ou pausa, sem desconto, para não lembrar do preço.
   - **Controle:** metade do público sorteada para não receber contato.
   - **Tamanho:** reservar parte dos 300 atendimentos mensais; definir previamente tamanho amostral, efeito mínimo detectável e duração. Se a capacidade não permitir potência adequada, tratar como piloto exploratório.
   - **Parada:** definir antes do sorteio um limite de dano, calendário de análises e critério estatístico de interrupção; não interromper por mera oscilação amostral.
   - **Limite:** a saída do anual só se confirma no aniversário, então parte do efeito pode ficar fora das semanas do plano. O desligamento da renovação serve como indicador antecipado.
4. **O cupom é o item caro.** No mensal, ele só se paga se até cerca de 14% do grupo usar o desconto (PR #5). No anual, a campanha aumentou o desligamento da renovação: o cupom em massa no anual tem custo e risco.
5. **O efeito por WhatsApp e CS é premissa.** O uplift medido vale para push e e-mail; os custos por saída evitada desses canais (tabela acima) são cenários, não resultados.

## Fontes

- Enunciado do case, seção 03 (Premissas de negócio): preços, taxas, custo de servir, canais, tetos, ofertas e orçamento.
- Tabela de preços da API da Anthropic, Claude Haiku 5.5, consultada em 12/12/2026: platform.claude.com/docs/en/about-claude/pricing.
- Câmbio: dólar comercial a R$ 5,714 no fechamento de 09/12/2026 (Space Money).
- Efeito da campanha e custo por saída evitada: PR #5, `saidas/campanha/custo_por_saida_evitada.csv`.
