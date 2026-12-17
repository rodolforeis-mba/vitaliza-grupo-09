# Vitaliza | Etapa 2 concluída: segmentação por K-Means

> **Documento histórico (etapa 1, novembro de 2026).** Mantido para registro. A segmentação atual está em [Segmentacao_KMeans_3_3.md](Segmentacao_KMeans_3_3.md) e [Personas_3_4.md](Personas_3_4.md); a entrega final, no [README](../../README.md#entrega-final-20122026).

**Data-base:** 01/09/2026 (atributos até 31/08/2026). **Coorte:** 14.319 assinaturas pagantes, 14.319 contas distintas. **Situação:** modelagem e segmentação executadas, sem gerar o HTML final. **Fontes:** base processada da Etapa 1; aula 3 Inteli, especialmente avaliação por inércia, silhueta, estabilidade e leitura de negócio (páginas 80–92). Nenhum dado bruto ou arquivo GitHub foi alterado.

## 1. Objetivo e unidade analítica

Particionar clientes pagantes ativos no início de setembro por **comportamento observado antes de setembro**, produzindo segmentos operacionais para posterior interpretação e avaliação de churn. Uma observação por usuário/assinatura. A variável de desfecho `churn_setembro_snapshot_provisorio` foi mantida em arquivo separado e **não entrou no treinamento nem na escolha de K**.

## 2. Sete variáveis usadas no treinamento

| Variável | Definição de julho e agosto | Justificativa |
|---|---|---|
| treinos_bi_2m | Soma de treinos registrados no BI | Frequência no produto |
| dias_ativos_2m | Soma de dias ativos do BI | Regularidade |
| sessoes_app_2m | Soma de sessões do aplicativo | Engajamento digital |
| treinos_validos_2m | Soma de treinos detalhados deduplicados e válidos | Atividades inclusive sincronizadas |
| tempo_assinatura_dias | Dias desde o início, em 01/09 | Maturidade da relação |
| tendencia_atividade | (ago − jul) / (ago + jul + 2), de −1 a +1 | Tendência de frequência |
| fracao_ar_livre | (treinos ao ar livre jul + ago) / (todos treinos BI jul + ago); se não treinou = 0 | Preferência de modalidade |

O BI de uso e os treinos detalhados não são intercambiáveis. Evitamos incluir diversas versões redundantes de duração, frequência e engajamento; ainda existe alguma correlação natural entre frequência, dias e sessões, a considerar em interpretação. **Não utilizados na clusterização:** idade, sexo, canal, plano, CEP, qualquer resultado de setembro, cancelamento e receita. Plano e canal servem somente para perfil descritivo posterior. Isso evita que diferenças contratuais dominem a distância euclidiana.

**Tratamento:** zeros de mês sem registro conforme decisão do responsável, guardando o indicador de ausência na Etapa 1; log(1+x) nos cinco campos de contagem/tenure, limitados ao percentil 99,5% para conter extremos; duas proporções mantidas no domínio original; padronização z-score (`StandardScaler`) de todas as sete variáveis. Os limites e as estatísticas da padronização estão salvos nos metadados e no arquivo `.npz`.

## 3. Procedimento e reprodutibilidade

`KMeans(init='k-means++', n_init=20, max_iter=300, random_state=42)` com distância euclidiana em sete variáveis padronizadas; testados K de 2 a 8. Silhueta calculada sobre amostra fixa aleatória de 1.800 usuários (não é silhueta integral), enquanto inércia, tamanhos de grupos, Davies-Bouldin e Calinski-Harabasz usam toda a coorte. Estabilidade medida por ARI entre o resultado principal e três reinicializações com sementes 7, 13 e 29, cada uma com n_init=5. Não é estabilidade em novas coortes nem validação temporal fora da amostra.

| K | Silhueta amostral | ARI médio | Menor grupo | Menor grupo (%) | Inércia |
|---:|---:|---:|---:|---:|---:|
| 2 | 0,361 | 0,998 | 4.639 | 32,40% | 62.349 |
| 3 | 0,294 | 0,997 | 2.381 | 16,63% | 49.805 |
| 4 | 0,312 | 0,997 | 1.430 | 9,99% | 40.389 |
| **5** | **0,320** | **0,998** | **1.315** | **9,18%** | **34.532** |
| 6 | 0,305 | 0,997 | 1.282 | 8,95% | 30.708 |
| 7 | 0,296 | 0,947 | 1.231 | 8,60% | 28.319 |
| 8 | 0,301 | 0,926 | 1.186 | 8,28% | 26.315 |

**Seleção: K=5.** O maior índice de silhueta é K=2; esta é a melhor solução para uma dicotomia simples entre uso baixo e alto. K=5, por outro lado, obtém silhueta maior que K=3, 4, 6, 7 e 8, estabilidade praticamente perfeita sob reinicializações e pelo menos 9% da base por grupo, revelando diferenças claras de tempo como assinante e preferência de treino. É uma opção multicritério **deliberada e explicitada**, não uma otimização única da silhueta nem imposição prévia de cinco personas. K=4 também é aceitável, mas junta comportamentos moderados diferentes. K=6 aumenta a granularidade com perda de silhueta; K=7 e 8 ficam menos estáveis.

## 4. Perfis dos cinco clusters

Medianas de julho+agosto/2026, exceto tamanho; as etiquetas são descritivas provisórias, sem caráter de persona definitiva.

| ID | Nome operacional | Clientes | % da base | Treinos BI | Dias ativos | Sessões app | Treinos válidos detalhados | Tenure dias | Fração ao ar livre (mediana) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | Moderados com foco em treino não ao ar livre | 2.374 | 16,58% | 6 | 5,5 | 9 | 14 | 298 | 0% |
| 1 | Frequentes e engajados | 5.434 | 37,95% | 22 | 18 | 29 | 24 | 290 | 76% |
| 2 | Moderados ao ar livre | 3.114 | 21,75% | 4 | 4 | 7 | 12 | 296,5 | 100% |
| 3 | Pouco ativos ou inativos no aplicativo | 2.082 | 14,54% | 0 | 0 | 2 | 0 | 351,5 | 0% |
| 4 | Novos assinantes em aceleração | 1.315 | 9,18% | 6 | 5 | 8 | 9 | 19 | 75% |

**Leitura:** cluster 3 é predominantemente anual (~95%) e de baixa atividade. Isso não autoriza inferir que o plano anual cause saída ou que todos estejam insatisfeitos. Cluster 4 concentra recém-chegados com tendência positiva de atividades. As diferenças entre clusters não constituem efeito causal de qualquer variável.

## 5. Avaliação de churn estritamente pós-modelagem

Apenas **depois de fixar K=5** cruzamos o desfecho de setembro. Essa avaliação auxilia a etapa 3, mas não alterou o modelo:

| Cluster | Encerramentos | Base | Taxa observada |
|---:|---:|---:|---:|
| 0 | 85 | 2.374 | 3,58% |
| 1 | 161 | 5.434 | 2,96% |
| 2 | 166 | 3.114 | 5,33% |
| 3 | 243 | 2.082 | 11,67% |
| 4 | 59 | 1.315 | 4,49% |
| Total | 714 | 14.319 | 4,99% |

Não usar essas taxas como probabilidade individual preditiva, principalmente porque tempo de assinatura e ciclo de renovação anual diferem entre grupos. A etapa 3 deverá explorar controles por plano, duração, canal e coortes, intervalos de confiança, consistência temporal e desenho de ações/experimentos antes de atribuir risco, impacto ou prioridade.

## 6. Auditorias e limites

- Cobertura dos cinco clusters: 14.319/14.319 = **100%**; sem segmentos residuais e sem perda de linhas.
- `cluster_id` não é ordinal, não indica ranking de risco ou valor.
- Ausências mensais convertidas em zero por decisão específica, com rastreabilidade de ausência mantida na Etapa 1.
- Variação de início de assinatura pode influenciar o cluster 4, e plano anual se associa fortemente ao cluster 3; isso deve ser contextualizado, não usado como prova causal.
- Não houve treinamento supervisionado, cálculo de previsão de churn, validação por períodos futuros ou uso de dados de setembro na formação dos grupos.
- As métricas de silhueta são amostrais e dependem das sete variáveis, transformação e escala. Conjuntos alternativos de variáveis podem produzir grupos diferentes.
- Receita líquida de setembro recalculada em 28/11/2026 (R$ 436.442,35, igual à referência da aula); não é atributo do treinamento.

## 7. Arquivos

- `segmentacao_clientes_kmeans.csv`: um usuário por linha, cluster e sete atributos explicativos, além de poucos dados para perfilagem.
- `perfis_clusters.csv`: estatísticas agregadas dos segmentos.
- `comparacao_k_2a8.csv`: métricas para cada K.
- `auditoria_churn_por_cluster_NAO_USADO_TREINO.csv`: desfecho posterior, auditado somente após escolha de K.
- `projecao_pca_amostra.csv`: projeção de 3.500 observações para visualização posterior, não usada no K-Means.
- `modelo_kmeans_parametros.npz`: centros, médias, escalas, nomes das features e K.
- `metadados_modelagem.json`: transformações, percentis e decisões.
- `vitaliza_etapa2_modelagem.py`: código completo e reproduzível.

**Critério de passagem:** item 2 **concluído**. Item 3 poderá aprofundar interpretações, estabilidade temporal, risco de churn e recomendações com controles; o HTML interativo permanece exclusivamente para a entrega final.