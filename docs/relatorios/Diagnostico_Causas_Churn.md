# Por que o churn subiu em 2026

O churn mensal passou de 5,6% em 2025 para 6,6% de janeiro a setembro de 2026. O enunciado não diz por quê. Este diagnóstico compara cada mês de 2026 com o mesmo mês de 2025 e separa a alta em causas. Dados até 30/09/2026.

## Em resumo

Três choques explicam a alta de 1,0 ponto percentual (pp). Dois deles já passaram; o terceiro vai voltar.

| Causa | Peso na alta | Saídas a mais (jan-set) | Ainda age? |
| --- | ---: | ---: | --- |
| Mudança de preço do mensal, de R$ 34,90 para R$ 39,90 em 01/03 | +0,59 pp | 747 | Não: a saída do mensal voltou ao normal em agosto |
| Mais anuais chegando ao aniversário | +0,51 pp | 643 | **Sim:** cresce em jan/2027 (955 renovações) |
| Falha de GPS no Android em maio e junho | +0,26 pp | 331 | Não, se a falha não voltar |
| Renovação do anual um pouco pior | +0,09 pp | 115 | Pequeno |
| Janeiro e fevereiro no mensal | 0,00 pp | 2 | — |
| Agosto e setembro abaixo de 2025: quem sairia pelo preço já tinha saído | −0,12 pp | −155 | — |
| Base com menos mensais, que saem mais | −0,33 pp | −415 | Ajuda |
| **Total** | **+1,01 pp** | **1.268** | |

![O que explica a alta](../../saidas/diagnostico/decomposicao_alta_churn.png)

**Não é causa:**
- **Falha de pagamento.** Era o motivo de 7,8% das saídas em 2025 e de 6,9% em 2026.
- **Canal de aquisição.** A mistura de canais é quase a mesma nos dois anos. Os assinantes vindos de influenciador saem mais (9,0% contra 5,9% a 6,6% dos outros canais em 2026), mas passaram só de 12,1% para 13,8% da base.

## Como foi medido

1. **Painel mês a mês** (`src/diagnostico/painel_churn.py`). Para cada mês de jan/2025 a set/2026, o painel registra os pagantes ativos no início do mês e quem saiu dentro do mês. A definição é a do enunciado. O painel tem 260.328 linhas (assinante × mês) e 29.484 assinantes, e reproduz os números oficiais: 5,6% em 2025, 6,6% em 2026 e 8,1% em abril.
2. **Quatro grupos:** mensal no Android, mensal no iOS, anual no mês do aniversário e anual fora do aniversário. Nenhum assinante troca de plano ou de canal nos eventos, então plano e canal vêm do retrato.
3. **Decomposição** (`src/diagnostico/causas_churn.py`). A diferença de cada mês para o mesmo mês de 2025 se divide em duas partes:
   - **composição:** a base mudou de formato;
   - **taxa:** o mesmo grupo saiu mais.

   A falha de GPS é a distância entre a saída do mensal no Android e a do mensal no iOS em junho e julho. O resto da alta do mensal de março a julho fica com o preço. As partes somam exatamente a diferença.

## As evidências

### 1. Preço do mensal

- **A mudança de preço.** Em fevereiro, as 6.113 cobranças aprovadas do mensal foram de R$ 34,90. Em março, 6.705 foram de R$ 39,90 e só 30 de R$ 34,90. O aumento de 14% valeu para toda a base de uma vez.
- **A saída do mensal sobe nos dois sistemas.** Fica em 11,2% em março, 14,5% em abril e 13,2% em maio, contra 8,6% a 9,5% nos mesmos meses de 2025. Como Android e iOS sobem juntos, a causa não é o aplicativo.
- **O efeito se esgota.** Em agosto e setembro, a saída do mensal ficou abaixo de 2025 (6,4% em setembro, contra 8,2%): quem sairia pelo preço saiu antes.

### 2. Mais anuais chegando ao aniversário

- **Quase todas as saídas do anual acontecem no aniversário:** 4.177 de 4.300.
- **A taxa de não renovação não mudou.** No mês do aniversário, 43,0% não renovavam em 2025 e 44,3% não renovam em 2026.
- **O número de aniversários mudou.** A empresa vende mais planos anuais desde meados de 2024. Essas pessoas agora chegam ao aniversário, e a parte do anual que está no mês do aniversário subiu de 3,6% a 5,1% (primeiro semestre de 2025) para 5,5% a 9,4% (2026).
- **O pico ainda vem.** Em janeiro de 2027 renovam 955 anuais, e 320 deles já desligaram a renovação em 30/09 ([`renovacoes_anual_por_mes.csv`](../../saidas/roi/renovacoes_anual_por_mes.csv)).

### 3. Falha de GPS no Android

| Medida | Antes | Maio e junho de 2026 |
| --- | --- | --- |
| Treinos no app com GPS registrado, Android | 100% | 84% |
| Treinos no app com GPS registrado, iOS | 100% | 100% |
| Chamados técnicos ao suporte por mês | cerca de 20 | 383 e 310 |
| Chamados técnicos de quem usa Android | — | 97% |
| Chamados técnicos abertos ou sem resposta | — | 67% |
| Saída do mensal, Android × iOS (jun e jul) | igual em 2025 | 13,9% × 8,2% e 14,4% × 9,0% |

Os chamados dizem "o app não grava meu percurso desde a atualização" e "GPS parou de funcionar no meu android". A saída sobe um mês depois da falha, no mês da cobrança seguinte.

![Saída por plano e sistema](../../saidas/diagnostico/churn_por_plano_sistema.png)

### 4. O que a pesquisa de saída diz, e o que ela não diz

"Preço" é o motivo mais marcado: 264 das 643 respostas. Mas, entre os 187 que marcaram "preço" e deixaram comentário:
- **52% falam de objetivo cumprido**, como "já fiz a prova, agora não preciso mais" ou "era só até a viagem pra praia";
- **12% falam de problema técnico;**
- **nenhum fala de preço.**

Na opção "outro", 78% dos comentários também falam de objetivo cumprido ([`pesquisa_saida_temas.csv`](../../saidas/diagnostico/pesquisa_saida_temas.csv)).

**Leitura:** a pesquisa só começou em 01/06, depois do pico do preço, e cobre só quem paga pelo site. Ela mostra outro motivo, que existe desde antes de 2026: **muita gente assina para um objetivo com data e sai quando ele termina.** Não explica a alta, mas explica boa parte do churn de fundo.

## O que isso muda no plano

| Achado | Resposta | Onde |
| --- | --- | --- |
| A maior parte da alta (preço e GPS) já passou | A meta de 5,6% depende de não repetir os choques | Fora do CRM |
| Reajuste para todos de uma vez | Próximo reajuste com aviso antes e preço mantido para quem religar a renovação | Produto e preço |
| Falha de versão no Android sem resposta | Fechar os chamados abertos, avisar a correção e testar a versão antes de publicar | Produto e suporte |
| Mais anuais no aniversário, com pico em jan/2027 | Onda 3: CS para o anual que desligou a renovação, antes do vencimento | [`ROI_Plano_Retencao.md`](ROI_Plano_Retencao.md), plano em ondas |
| Assinatura por objetivo | Sugerir o próximo objetivo quando a prova ou a meta termina | Produto (hipótese a testar) |

## Limites

- São associações no tempo, não prova de causa. O preço e a falha de GPS têm um sinal forte: mês certo, grupo certo e um grupo de comparação que não mudou (o iOS para o GPS; o anual para o preço). O peso de cada causa é uma estimativa.
- Jan-set/2026 é comparado com jan-set/2025 (5,61%). A média dos 12 meses de 2025 é 5,63%.
- A pesquisa de saída cobre só o site, desde 01/06, e o comentário é opcional.
- O painel usa assinaturas, usuários, pagamentos, chamados, treinos e pesquisa. Não usa posts, mapas de calor nem onboarding.

## Como reproduzir

```
python src/diagnostico/painel_churn.py   # painel em dados/processados/diagnostico/ (fora do Git)
python src/diagnostico/causas_churn.py   # tabelas e gráficos em saidas/diagnostico/
```

Saídas: [`decomposicao_alta_churn.csv`](../../saidas/diagnostico/decomposicao_alta_churn.csv), [`decomposicao_por_mes_grupo.csv`](../../saidas/diagnostico/decomposicao_por_mes_grupo.csv), [`churn_por_grupo.csv`](../../saidas/diagnostico/churn_por_grupo.csv), [`evidencias.csv`](../../saidas/diagnostico/evidencias.csv), [`gps_ok_por_sistema.csv`](../../saidas/diagnostico/gps_ok_por_sistema.csv), [`chamados_por_categoria.csv`](../../saidas/diagnostico/chamados_por_categoria.csv) e [`pesquisa_saida_temas.csv`](../../saidas/diagnostico/pesquisa_saida_temas.csv).
