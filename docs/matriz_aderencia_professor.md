# Matriz de aderência à correção do professor — Vitaliza G08

**Referência:** arquivo de correção recebido em 16/12/2026.  
**Base da auditoria:** versão atual da `main` (commit `9a7d9e3`), histórico de PRs #1–#9, relatórios e artefatos agregados versionados.  
**Status não equivale a aprovação do professor:** indica o que é possível comprovar no repositório e o que ainda precisa de validação.

| Critério | Avaliação original | Situação na versão atual | Evidência / pendência |
|---|---|---|---|
| 1.1 Ambiente e contribuição | Não atende | **Parcial** | Há PRs e revisões posteriores (#4, #7 e #9), mas o histórico de contribuição original é irreversível. O Git registra contribuições de Gabriel, Gabriela e Rodolfo; Thiago aparece como revisor no #9. Não há evidência de contribuição técnica de Tarsila. Não inventar commits ou atribuições retroativas. |
| 1.2 Documento executivo | Parcial | **Parcial** | O HTML nesta branch passa a abrir com o perfil dos assinantes e separa as taxas de risco por plano. O mini deck de 15/11 continua baseado no K-Means antigo e centrado em churn; há um novo gerador, mas o PPTX ainda precisa ser produzido e revisado. O PDF executivo também precisa ser revisto/gerado a partir do resumo atualizado. |
| 1.3 Documentação técnica | Parcial | **Parcial** | Scripts de EDA, segmentação e personas estão versionados. Dados brutos e tabelas por assinante permanecem privados. Há inconsistências históricas corrigidas nesta branch; a reprodução integral depende do data room. |
| 2.1 Conteúdo | Parcial | **Parcial** | README e AGENTS passam a declarar como pergunta principal quem são os assinantes. O relatório de EDA e o de clusters já descrevem perfis. A versão executiva em PDF/deck ainda precisa ser substituída. |
| 2.2 Storytelling | Parcial | **Parcial** | O HTML e o resumo executivo seguem perfil → exploração → segmentação → caracterização → leitura adicional de retenção. O mini deck antigo não segue essa narrativa e não deve ser entregue como peça final; o novo gerador ainda precisa ser executado. |
| 2.3 Conexão com o módulo | Parcial | **Parcial** | O relatório explica a silhueta de 0,337 como separação limitada e registra estabilidade/sensibilidade. A trilha completa do que cada integrante pediu, conferiu e decidiu com IA ainda não está documentada. |
| 3.1 Limpeza e preparação | Atende | **Atendido documentalmente** | Regras de contas de teste, duplicidade de pagamentos e caminhos foram implementadas em `src/etapa1/` e registradas em `decisoes.md`; não reexecutei a base original nesta sessão. |
| 3.2 Análise exploratória | Parcial | **Atendido documentalmente** | `EDA_Perfil_Assinantes.md` descreve perfil, objetivos, plano, região, relógio, distribuições e variáveis candidatas sem usar churn como eixo. A EDA foi publicada antes do PR #4 da segmentação revisada e suas três medidas foram aprovadas no review do PR #4. A reprodução desta sessão não foi executada. |
| 3.3 Técnicas de segmentação | Parcial | **Parcial** | O PR #4 foi aprovado pela Gabriela após execução com dados originais: três medidas, K=4 e grupo Sem treino. O script para a população ativa de 30/09 está versionado, mas falta executá-lo e conferir a reconciliação com o data room. |
| 3.4 Caracterização e contexto de negócio | Parcial | **Parcial** | Personas seguem os cinco grupos e agora incluem recomendações de produto, conteúdo e comunicação. A aprovação do plano de intervenção por Negócios ainda está pendente; recomendações são hipóteses. |
| 3.5 Interpretação e insights | Parcial | **Atendido documentalmente** | As taxas mensal e anual foram separadas e o churn é leitura posterior. As recomendações de produto, conteúdo e comunicação foram explicitadas como hipóteses; a eficácia delas depende de validação experimental. |

## Decisões metodológicas desta correção

1. **Priorizar a devolutiva do professor:** a versão vigente do K-Means usa uma medida por dimensão (frequência, modalidade e tempo de assinatura), em vez de preservar as sete variáveis redundantes do modelo inicial.
2. **Não misturar ausência de observação com ausência de treino:** quem não treinou na janela observada é separado; quem assinou em setembro não teve janela prévia comparável e recebe categoria própria, sem ser forçado a um cluster.
3. **Não misturar riscos contratuais:** saída mensal, não renovação anual no aniversário e encerramento de anuais fora do aniversário têm denominadores e oportunidades diferentes.
4. **Não apresentar hipótese como resultado:** produto, conteúdo, comunicação e contato do CS precisam de teste com grupo de controle.

## Bloqueios para declarar aderência integral

- Executar `python -m unittest discover -s tests` e os scripts de EDA, K-Means, personas e classificação 30/09 com os arquivos originais do data room.
- Conferir se a classificação cobre exatamente a população ativa em 30/09 e reconciliar o total esperado de 14.753, sem expor identificadores no Git.
- Substituir o mini deck antigo e revisar o PDF executivo final.
- Registrar revisão independente do documento final e as contribuições reais de cada integrante. O histórico passado não pode ser reescrito.
