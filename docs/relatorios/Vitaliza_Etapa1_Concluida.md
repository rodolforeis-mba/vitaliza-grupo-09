# Vitaliza | Etapa 1: análise exploratória e preparação dos dados

> **Documento histórico (etapa 1, novembro de 2026).** Mantido para registro. A segmentação atual está em [Segmentacao_KMeans_3_3.md](Segmentacao_KMeans_3_3.md) e [Personas_3_4.md](Personas_3_4.md); a entrega final, no [README](../../README.md#entrega-final-20122026).

**Data de referência:** 30/09/2026. **Coorte da modelagem posterior:** assinantes pagantes elegíveis em 01/09/2026.  
**Status:** preparação analítica para K-Means concluída, com ressalva financeira explicitada no item 7.  
**Fonte da metodologia:** aulas 2 e 3 Inteli; dicionário oficial e documentação de trabalho do GitHub. **Nenhuma alteração aos arquivos brutos.**

## 1. Escopo e rastreabilidade

- 11 arquivos CSV: **1.446.269 linhas**, sem duplicação exata nas chaves verificadas. `pagamentos(1).csv` é a cópia canônica disponível nesta sessão, não uma segunda base.
- `atividades.parquet`: **1.254.475 linhas**, 11 colunas, dois grupos físicos. Leitura realizada por leitor local de Parquet/Thrift/Snappy, sem dependências externas novas.
- Dois arquivos ZIP de heatmaps são fontes de imagem do data room; não se transformaram em atributos na etapa 1. Sua inclusão numa modelagem futura deverá ser justificada e processada separadamente.
- Foram preservados os originais; toda transformação foi gerada em `/mnt/data/vitaliza_etapa1_processados/`.

## 2. Cinco dimensões da qualidade

| Dimensão | Evidência | Decisão |
|---|---|---|
| Completude | 5.467 objetivos de onboarding ausentes; 72.873 planos vazios em eventos, concentrados em eventos cujo plano não é obrigatório | Preservar ausências válidas; criar indicadores de ausência quando aplicável |
| Validade | 3.649 treinos com duração zero, 951 com distância >200 km | Sinalizar sem apagar; retirar somente de métricas afetadas |
| Consistência | `run`/`corrida`, `walk`/`caminhada`, `ride`/`pedal`, `strength`/`forca`; fusos de Garmin, lojas e site | Usar campo categórico normalizado e horários de Brasília, mantendo original |
| Unicidade | 9.383 pares de treinos sincronizados; 93 aprovações repetidas por usuário/instante/método/valor | Marcar repetição técnica, sem remover fonte bruta; valor financeiro repetido é candidato de deduplicação |
| Temporalidade | BI usa zero explícito diferentemente em 2025 e 2026; retrato das assinaturas é de 01/10 | Distinguir ausência em auditoria, imputar zero somente nos atributos para o modelo por decisão expressa, reconstruir referência histórica pelos eventos |

### Outras verificações

- `usuarios.csv`: 1.094 CEPs com zero inicial ausente no carregamento numérico: usar texto e `zfill(3)` nas derivações; 1.894 vazios permanecem vazios.
- `usuarios.csv`: 16.067 variantes de caixa do sistema normalizadas; 606 idades inválidas para a faixa 0–115 em 01/09/2026 marcadas e mantidas como ausentes para modelagem.
- `pagamentos.csv`: 19.750 valores com representação monetária em formato brasileiro; convertidos para centavos inteiros. Nenhum valor inválido após conversão.
- Sem IDs repetidos de assinatura entre usuários, pares repetidos de amizade, IDs repetidos de post ou duplicação usuário-mês de uso mensal nos dados verificados.

## 3. Treinos: regra de cinco minutos aplicada

1. Converter horários de Garmin de UTC para Brasília **subtraindo três horas**, conforme a divergência demonstrada no material de aula. Preservar `inicio` bruto.
2. Normalizar modalidade em português e inglês (`run`, `walk`, `ride`, `strength`), mantendo `tipo` bruto.
3. Identificar pares de mesmo `user_id`, modalidade normalizada e duração igual, com horários de início separados por até **5 minutos** e fontes diferentes.
4. Quando as duas distâncias estão presentes, exigir diferença <= maior entre **0,1 km e 2% da maior distância**. Quando não estão, usar os demais critérios e sinalizar a limitação.
5. Selecionar pares um a um, priorizando conservar registro originado do app. Marcar a segunda ocorrência como duplicada, sem apagar.

**Resultado exato reproduzido:** 9.383 pares (4.184 Apple Health; 5.199 Garmin), número idêntico ao exemplo da aula. 

| Indicador | Registros |
|---|---:|
| Registros originais | 1.254.475 |
| Duplicados de sincronização | 9.383 |
| Duração zero | 3.649 |
| Interseção duplicado e duração zero | 18 |
| **Válidos para contagem de atividade** | **1.241.461** |
| Válidos para métricas de distância (exige GPS/dado não nulo, distância <=200 km, duração positiva e não duplicado) | **671.584** |

As 951 distâncias acima de 200 km são invalidadas **na métrica de distância**; não se remove automaticamente um treino inteiro por essa anomalia. O mesmo cuidado vale para a frequência cardíaca e métricas derivadas.

## 4. População, churn e proteção temporal

- Assinaturas históricas: **32.643** (cada conta possui no máximo uma neste conjunto, embora o dicionário admita múltiplas em geral).
- **14.753 pagantes ativos no corte de 30/09/2026**, excluindo cortesias; coerente com o número de controle da aula.
- **14.319 assinaturas elegíveis em 01/09/2026**, 14.319 usuários únicos.
- **714 encerramentos** da coorte entre 01/09 e 30/09: **4,9864%**. Três outras assinaturas iniciaram e terminaram em setembro, totalizando 717 encerramentos do mês.
- Todas as **717** datas de fim de setembro coincidiram com um evento `assinatura_expirada` no mesmo dia de Brasília, sem faltar correspondências.
- O log de eventos não contém `assinatura_id`, porém nesta extração `assinaturas.csv` não repete `user_id`: a ligação por conta é inequívoca para a coorte auditada. Isto não deve ser presumido para bases futuras.
- Plano e canal presentes nos eventos anteriores a 01/09 foram recuperados para **100% da coorte** e **não divergiram** do retrato posterior. Dados do futuro (churn de setembro, data de fim, status atual e interação da campanha pós-observação) **não estão na matriz de atributos**.

## 5. Ausências de uso e granularidade

A decisão do responsável foi: **tratar mês ausente como zero nos atributos do modelo**, preservando indicador específico `uso_ausente_convertido_zero_{jul,ago}`.

| Indicador | Julho | Agosto |
|---|---:|---:|
| Assinantes da coorte sem linha no BI mensal | 1.266 | 335 |
| Contas com zero atividades após preparação dos dados do BI | 3.271 | 2.415 |
| Treinos válidos nos registros detalhados, para a coorte | 112.018 | 131.562 |
| Atividades no BI mensal, para a coorte | 79.047 | 92.735 |

**Atenção:** atividades do BI mensal e registros detalhados de treinos são séries distintas. O primeiro consolida uso do produto; o segundo inclui sincronizações de aparelhos, já filtradas pela regra de duplicidade. Elas não são intercambiáveis. No K-Means, a escolha e importância relativa dessas fontes deve ser documentada na etapa 2.

## 6. Base preparada

Arquivo: `base_etapa1_preparada_para_kmeans.csv` com **14.319 linhas e 35 colunas**, uma por usuário/assinatura elegível. Reúne cadastro limitado a campos pertinentes, plano/canal históricos, duração da assinatura e métricas anteriores a setembro do BI e de treinos deduplicados. Sem e-mails, comentários livres, texto de suporte ou CEP individual. 

Arquivo separado: `desfecho_setembro_separado.csv`, com `churn_setembro_snapshot_provisorio`, **não poderá ser utilizado como variável de entrada no K-Means**. Na etapa 2, nomear o desfecho operacional como encerramento efetivo em setembro, não cancelamento solicitado.

Ainda não foram executadas escala, codificação numérica, seleção de atributos e escolha do número de clusters: são atividades da etapa 2.

## 7. Financeiro

| Indicador, setembro | Valor | Situação |
|---|---:|---|
| Aprovações registradas (7.176 lançamentos) | R$ 499.402,40 | Calculado dos CSVs |
| 93 repetições candidatas de aprovações | R$ 6.830,70 | Marcadas por conta/instante/método/valor |
| **Receita bruta após repetição técnica** | **R$ 492.571,70** | Reconciliada com aula 2 (arredondada R$ 492.572) |
| **Receita líquida após taxas por canal** | **R$ 436.442,35** | Recalculada em 28/11/2026 com as taxas da seção 03 do enunciado; confere com a referência da aula 2 (R$ 436.442) |
| Taxas retidas (lojas 15%, cartão 3,5%, Pix 0,99%) | R$ 56.129,35 | Lojas R$ 52.278,48; cartão R$ 3.381,18; Pix R$ 469,69 |

**Atualização de 28/11/2026:** a ressalva original desta seção foi resolvida. As taxas estão na seção 03 do enunciado (`docs/`), e `src/validacao/recalculo_valores.py` aplica cada taxa à cobrança aprovada de setembro, sem as 93 repetições, em `Decimal` e com arredondamento só no total. O resultado é R$ 436.442,35, e os líquidos unitários conferem com o enunciado (R$ 33,92 · 38,50 · 39,50 · 254,92). Estornos e chargebacks de setembro (18 cobranças, −R$ 3.058,20) ficam fora desse líquido, como na referência. O detalhe está em `saidas/validacao/`.

## 8. Critérios de aceite da etapa 1

- [x] Integridade dos arquivos brutos mantida.
- [x] Identificação e marcação de anomalias, sem exclusões físicas.
- [x] Leitura completa de `atividades.parquet` e deduplicação validada contra os 9.383 pares da aula.
- [x] Ajustes de fusos, formatos, categorias e zeros aprovados.
- [x] Reconciliação da base pagante e do churn efetivo.
- [x] Coorte sem duplicidade e sem desfecho futuro entre as variáveis para clusterização.
- [x] Cálculo de receita bruta, com receita líquida oficial identificada como referência externa.
- [x] Reproduzir o cálculo líquido com as taxas do enunciado (28/11/2026, `saidas/validacao/receita_setembro_por_metodo.csv`).

**Decisão de passagem:** ETAPA 1 APROVADA TECNICAMENTE PARA INICIAR K-MEANS. A reconciliação do líquido é pendência de transparência financeira, não de integridade da matriz de segmentação.