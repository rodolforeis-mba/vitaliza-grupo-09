# HISTÓRICO — análise do modelo original | Vitaliza Etapa 3: interpretação dos cinco clusters

> Este documento usa os clusters antigos de K=5 e está superado pela correção do item 3.3. Não usar seus nomes, tamanhos ou taxas como resultado vigente. Consulte [Segmentacao_KMeans_3_3.md](Segmentacao_KMeans_3_3.md) e [Personas_3_4.md](Personas_3_4.md).
**Situação: item 3 concluído em 07/11/2026.** A apresentação HTML permanece exclusiva da etapa 4. **Não houve alteração no GitHub nem nos dados brutos.**

## 1. Pergunta de negócio e método
Quais segmentos apresentam maior perda observada de assinaturas, como interpretar essas diferenças de modo responsável e quais ações de retenção devem ser testadas primeiro? A base é a coorte de **14.319 assinantes pagantes em 01/09/2026**, com **714 encerramentos durante setembro**. Os clusters foram treinados **somente com informação disponível até agosto** e a etiqueta de churn não entrou na clusterização. A fonte da etiqueta é o desfecho da Etapa 1, confirmado pelos eventos de expiração.

A análise utiliza intervalos de confiança Wilson de 95%, estratificação por plano/canal e exposição de renovação anual, GLM logística associativa com controles (cluster, plano, canal, log do tempo de assinatura e idade), exploração de chamados e recusas prévias, levantamento dos motivos registrados e da campanha. É pesquisa observacional para os clusters; nenhuma associação é descrita como efeito causal. As diferenças de taxas anuais entre renovações e não renovações mostram que **oportunidade de renovar** altera significativamente o denominador em um mês.

## 2. Taxa de encerramento observada, nível de incerteza e concentração
| Cluster | Perfil | Base | Saídas | Churn observado | IC Wilson 95% | % das 714 saídas |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Moderados guiados | 2374 | 85 | 3.58% | 2.90% a 4.41% | 11.9% |
| 1 | Frequentes | 5434 | 161 | 2.96% | 2.54% a 3.45% | 22.5% |
| 2 | Moderados ao ar livre | 3114 | 166 | 5.33% | 4.59% a 6.18% | 23.2% |
| 3 | Pouco ativos | 2082 | 243 | 11.67% | 10.36% a 13.12% | 34.0% |
| 4 | Novos em aceleração | 1315 | 59 | 4.49% | 3.49% a 5.74% | 8.3% |

A heterogeneidade entre taxas por cluster é estatisticamente detectável (qui-quadrado 254.7, p=6.2e-54), mas isso não prova que pertencer a um cluster *cause* encerramento. O cluster 3 representa **14,54% da base e 34,0% das saídas**, concentrando 243 encerramentos; o cluster 1 representa 37,95% da base e 22,5% das saídas.

## 3. Principal descoberta: a renovação anual muda completamente a leitura
Uma anuidade que não vence em setembro quase nunca pode terminar no mesmo mês. Foi construída **uma aproximação da janela de renovação** marcando assinantes anuais cujo mês do início da assinatura é setembro. É um proxy, não uma data contratual de renovação auditada. Para mensalistas, setembro constitui oportunidade de continuidade em ciclo mensal.

| Cluster | Anuais com aniversário em setembro (n) | Saídas na janela | Churn na janela | Churn dos mensais | Churn anual fora da janela |
|---:|---:|---:|---:|---:|---:|
| 0 | 96 | 17 | 17.71% | 5.91% | 0.00% |
| 1 | 171 | 6 | 3.51% | 5.60% | 0.08% |
| 2 | 170 | 82 | 48.23% | 7.28% | 0.06% |
| 3 | 277 | 221 | 79.78% | 19.59% | 0.18% |
| 4 | 3 | 0 | 0.00% | 6.84% | 0.42% |

A maioria dos encerramentos anuais de setembro ocorreu no mês de aniversário: **326 de 334 encerramentos anuais (97,6%)**. No cluster 3, 221 das 243 saídas são de anuais com aniversário em setembro (90,9%). Esta concentração **não implica causalidade**: a renovação é a janela de decisão de continuidade e o comportamento anterior é uma característica associada. Nos anuais do cluster 3 nessa janela, a perda foi 221/277 (79,8%). No cluster 2, 82/170 (48,2%). No cluster 1, 6/171 (3,5%).

## 4. Diferenças por plano e controle de composição
No plano mensal, as taxas observadas foram: cluster 0 5,91%; 1 5,60%; 2 7,28%; 3 19,59% (apenas 97 usuários); 4 6,84%. Entre anuais, o risco observado é dominado pela proximidade da renovação, por isso a taxa bruta de anuais não é uma comparação justa sem a janela. A padronização apenas por composição de plano e a regressão ajustada mostram que a diferenciação dos clusters 2 e 3 não se resume ao número de anuais, mas ambas são análises descritivas, não preditores calibrados nem provas causais.

No GLM com ajuste por plano, canal, log de tenure, idade e indicador de oportunidade de renovação, tomando cluster 1 como referência, as razões de chances (odds ratios) foram:

| Cluster versus 1 | Odds ratio ajustada | IC 95% | Interpretação |
|---|---:|---:|---|
| 0 | 1.21 | 0.91–1.60 | intervalo inclui 1 |
| 2 | 2.11 | 1.67–2.66 | associação positiva após os controles |
| 3 | 9.69 | 7.26–12.93 | associação positiva após os controles |
| 4 | 0.89 | 0.58–1.35 | intervalo inclui 1 |

**Atenção:** o ajuste de renovação anual usa proxy, e as odds ratios podem parecer muito altas por haver poucos encerramentos anuais fora da renovação. O modelo não deve orientar decisões individuais nem ser anunciado como probabilidade prevista de churn. A regressão foi usada apenas como análise de sensibilidade.

## 5. Evidência complementar: suporte, cobrança, pesquisa e campanha
**Suporte:** em julho–agosto, 339 clientes da coorte tiveram chamados. Por exemplo, no cluster 0 foram 10 saídas entre 68 usuários com chamado (14,71%), ante 75/2.306 (3,25%) sem chamado. O número de chamados é pequeno e ocorre por motivos heterogêneos; indica público para diagnóstico, não causa isolada.

**Recusas de cobrança:** no cluster 1, 16 de 120 clientes com alguma recusa entre julho e agosto encerraram em setembro (13,33%), versus 145/5.314 (2,73%) entre os demais. Os registros indicam associação e possível necessidade de régua de recuperação, mas não permitem atribuir a perda à recusa antecedente. Também não permitem estimar um retorno financeiro sem dados de custos e margem.

**Motivos administrativos de fim:** em toda a coorte, predominam `renovacao_desligada`, seguida por `falha_pagamento`; esse campo registra um mecanismo administrativo, não necessariamente a motivação humana. No cluster 3 foram 236 casos de renovação desligada, 3 falhas de pagamento, 2 chargebacks e 2 reembolsos. A pesquisa de saída contém resposta somente de uma minoria e está fortemente restrita ao site; não generalizar para app store e Google Play.

**Campanha randomizada de agosto:** a distribuição e diferenças descritivas entre `controle`, `desafio`, `cupom` e `conteudo` foram tabuladas separadamente. **Não estimamos efeito causal da campanha dentro dos clusters**: os clusters usam os dados de agosto após o sorteio e, para a coorte de setembro, a inclusão depende de continuar ativo após a campanha, criando risco de seleção e condicionamento pós-tratamento. Se for analisar o experimento causalmente, usar todos os 14.120 originalmente sorteados, o desfecho em janela comparável e a atribuição original (intention-to-treat), em estudo específico.

## 6. Recomendações por segmento e testes propostos
| Ordem | Cluster | Principal hipótese | Ação concreta proposta | Público-alvo/gatilho | Indicadores do teste |
|---:|---|---|---|---|---|
| 1 | 3 | Perda de valor percebido antes da renovação; não confundir inatividade do app com sedentarismo | Piloto controlado de retomada opt-in e jornada personalizada, 30–60 dias antes da renovação; oferecer diagnóstico de produto; não enviar lembretes agressivos de cobrança | Assinantes anuais com aniversário contratual próximo e 0–1 treino/mês | Renovação, churn incremental vs controle, reclamações, engajamento |
| 2 | 2 | Uso outdoor moderado talvez não sustente percepção de valor na anuidade | Testar recomendações de rotas, evolução pessoal e desafios ao ar livre antes da janela de renovação | Assinantes do cluster 2 que renovarão em 30–60 dias | Renovação incremental vs controle; retenção e uso ao ar livre |
| 3 | 4 | Recém-chegados em ativação ainda não consolidaram hábito | Trilha progressiva 7/30/60 dias, metas realistas e conteúdos conforme preferência; não oferecer desconto generalizado | Cluster 4, entrada nos primeiros 30 dias | Ativação, treinos em 30 dias e churn na próxima janela equivalente |
| 4 | 0 | Adoção moderada de treinos guiados e atrito na experiência | Personalização de treino curto, suporte proativo em problema declarado e correção de fricções | Cluster 0, sinais explícitos de suporte ou queda de sessões | Chamados resolvidos, retorno de uso e churn em renovação |
| 5 | 1 | Preservação da experiência de clientes frequentes | Manter estabilidade e progressão de treinos; testar benefícios não monetários com controle, evitando excesso de mensagens | Cluster 1, queda de atividade relativa ao próprio histórico | Retenção, queda de uso e satisfação |

**Prioridade é proposta, não efeito medido.** Para os clusters 3 e 2, a janela próxima à renovação é mais acionável do que taxas globais; para mensais, a comparação deve ser feita com outros mensalistas. Os testes devem randomizar dentro de públicos elegíveis, ter controle sem a intervenção e critérios de interrupção se aumentarem reclamações ou cancelamentos. Não estimar clientes salvos, ROI ou receita incremental sem medir efeito causal, alcance, margem e custos.

## 7. Qualidade, rastreabilidade e limitações
- **Uma linha por usuário/assinatura:** 14.319 registros, sem duplicação por junção; cluster definido antes do resultado de setembro; todos os cinco clusters preservados, sem redefinir K durante esta etapa.
- **Janelas temporais:** atividades de julho-agosto; encerramentos em setembro; suporte e pagamentos anteriores a setembro. O primeiro semestre não foi usado para uma avaliação temporal fora da amostra, pois exigiria refazer as features antes de cada mês.
- **Composição contratual:** muitos anuais fora do mês de aniversário não têm oportunidade usual de sair, razão pela qual as taxas globais de saída não são riscos comparáveis diretamente entre planos.
- **Incompletude das atividades:** meses sem registro foram transformados em zero na Etapa 1 por decisão do responsável; a origem foi preservada em indicadores. Não concluir que zero no aplicativo = ausência de exercícios físicos.
- **Causalidade:** o K-Means é não supervisionado. A relação entre engajamento e churn não prova que elevar treinos reduza saída; estratégias precisam ser testadas.
- **Tratamento de pesquisa:** a pesquisa é opcional e restrita aos clientes que cancelam no site. Motivos administrativos e respostas livres não são equivalentes.
- **Campanha:** o cruzamento entre cluster pós-campanha e grupo randomizado não é análise causal, e o estudo de eficácia da campanha exige outro desenho.
- **Receita:** bruta e líquida de setembro recalculadas e conferidas (R$ 492.571,70 e R$ 436.442,35; `saidas/validacao/`). Não extrapolar impacto financeiro sem efeito causal medido.
- **Generalização:** a avaliação reflete apenas setembro de 2026 e os parâmetros do K-Means vigente. Validar segmentos novamente em coortes posteriores antes de implantação.

## 8. Critério de conclusão da Etapa 3
**Concluída.** Entregues: perfis interpretados, churn com IC 95%, decomposição contratual e da janela de renovação, ajuste observacional documentado, sinais de pagamentos e suporte, pesquisa e campanha com limites, priorização de ações e desenho de métricas experimentais. A Etapa 4 deverá transformar os resultados agregados em HTML com filtros, sem incluir `user_id`, e incorporar arquivos `dados_agregados_para_html_final.json` e tabelas de apoio.

## 9. Arquivos do pacote
`vitaliza_etapa3_analise.py`, `vitaliza_etapa3_fechamento.py`, este relatório, `dados_agregados_para_html_final.json`, arquivos CSV agregados, dois gráficos PNG e `metricas_etapa3.json`. Nenhuma tabela com identificadores individuais é necessária para apresentar a etapa 3.