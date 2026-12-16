# Vitaliza | Grupo 8 | Perfil dos assinantes, segmentação e leitura adicional de retenção

## Acesso à apresentação

**[Abrir HTML interativo](saidas/dashboard/Vitaliza_Relatorio_Final_Interativo.html)**

O relatório é autônomo e pode ser aberto localmente no navegador após baixar o arquivo. Os filtros e gráficos não dependem de serviços externos.

## Estrutura publicada

- `docs/relatorios/`: relatórios técnicos das etapas 1, 2 e 3.
- `saidas/dashboard/`: HTML final atualizado; `dados_agregados_para_html_final.json` é um agregado histórico do modelo antigo e não alimenta o HTML atual.
- `saidas/segmentacao/`: métricas, perfis e cruzamentos da segmentação revisada; preferir estes arquivos aos agregados antigos de `saidas/etapa2/`.
- `saidas/segmentacao/`, `saidas/personas/` e `saidas/campanha/`: agregados vigentes da segmentação revisada, personas e experimento.
- `saidas/etapa2/` e parte de `saidas/etapa3/`: artefatos históricos do modelo antigo K=5; não usar seus nomes ou tamanhos de cluster como resultado atual.
- `src/etapa1/`, `src/eda/`, `src/segmentacao/` e `src/personas/`: scripts versionados de preparação, exploração, segmentação e caracterização.
- `docs/`: enunciado e dicionário de dados originais, já existentes no repositório.

## Materiais complementares e histórico

- **Mini deck de 15/11:** [`saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx`](saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx) é um artefato histórico baseado no modelo antigo K=5 e centrado em churn. Não deve ser usado como documento executivo final desta correção.
- **Novo gerador executivo:** `src/apresentacao/mini_deck_perfil_assinantes.py` cria uma apresentação curta a partir dos agregados atuais, começando pelo perfil dos assinantes. Execute `python src/apresentacao/mini_deck_perfil_assinantes.py`. O resumo atualizado está em [`docs/Resumo_Executivo_Assinantes.md`](Resumo_Executivo_Assinantes.md).
- **EDA do perfil dos assinantes:** `saidas/eda/perfil_assinantes/` contém distribuições, cruzamentos, objetivos, modalidade, relógio e estados de atividade, gerados por `src/eda/eda_perfil_assinantes.py`. `saidas/eda/` também mantém gráficos da exploração antiga, que não devem ser usados como narrativa principal.
- **Reprodução da segmentação revisada:** `src/segmentacao/kmeans_3_3.py` usa três medidas (treinos válidos, parcela ao ar livre e tempo de assinatura), quatro clusters e o grupo separado Sem treino. A revisão formal está no PR #4.
- **Decisões técnicas:** registradas no `decisoes.md` (11/11/2026).

## Validação de 28/11/2026

- **Números recalculados e conferidos:** [`saidas/validacao/validacao.md`](saidas/validacao/validacao.md), gerado por `src/validacao/recalculo_valores.py`. O script recalcula dos dados brutos a base de 30/09 (14.753), o churn mensal de 2025 e 2026, as saídas de junho a setembro, a campanha e a receita de setembro, e confere cada número com o enunciado e o dicionário. Resultado: 37 de 38 conferem exatamente, e o restante é uma ressalva explicada. As 21 verificações de chaves e relações estão ok.
- **Receita líquida de setembro:** R$ 436.442,35, com as taxas da seção 03 do enunciado.
- **Reprodução histórica:** a validação de 28/11 documenta a conferência da base, churn, campanha e receita. A versão vigente do K-Means (três medidas, K=4) foi revisada separadamente no PR #4 em 12/12.

Ordem para reproduzir a versão atual: `python -m unittest discover -s tests`, `python src/eda/eda_perfil_assinantes.py`, `python src/segmentacao/kmeans_3_3.py`, `python src/personas/personas_3_4.py`, `python src/segmentacao/classificar_ativos_3009.py` e `python src/apresentacao/mini_deck_perfil_assinantes.py`. A etapa de classificação 30/09 deve ser executada depois de gerar os grupos do modelo.

## Metodologia

Corte de negócio: **30/09/2026**. Coorte de treinamento: **14.319 assinantes pagantes em 01/09/2026**. O modelo revisado usa três medidas de comportamento e tenure, forma quatro clusters entre 13.192 pessoas que treinaram e mantém 1.127 sem treino em grupo separado. A silhueta de 0,337 indica separação limitada; os grupos são perfis operacionais, não fronteiras naturais. O desfecho posterior de churn não foi utilizado como variável de treinamento.

### Ressalvas

- O líquido de setembro **R$ 436.442** foi recalculado em 28/11/2026 com as taxas da seção 03 do enunciado (R$ 436.442,35) e confere com a referência da aula. Estornos e chargebacks do mês (R$ 3.058,20) não estão descontados.
- Os resultados de churn e das campanhas por segmento são descrições observacionais; não representam efeitos causais por si só.
- Dados brutos, identificadores individuais, arquivos processados por cliente e bases de treino não são publicados neste repositório por privacidade e tamanho; permanecem no data room privado.

## Reprodução

O registro de evidências disponíveis sobre uso de IA e revisão humana está em [`docs/registro_uso_ia.md`](registro_uso_ia.md). A matriz dos 11 critérios e das pendências está em [`docs/matriz_aderencia_professor.md`](matriz_aderencia_professor.md).

Os scripts atuais de EDA, segmentação, personas e classificação estão versionados no repositório e leem `dados/brutos/`; os dados originais, tabelas por assinante e saídas processadas com identificadores permanecem no data room privado e não são publicados por privacidade. A reprodução integral exige que o integrante autorizado copie os arquivos originais para `dados/brutos/`. A classificação da população ativa em 30/09 pode ser gerada por `src/segmentacao/classificar_ativos_3009.py`; assinantes que começaram em setembro recebem a categoria explícita **Novo em setembro · sem janela comparável**, pois não têm observação prévia de julho/agosto. A execução com o data room original ainda precisa ser feita para confirmar contagens e reconciliar os 14.753 registros.

Esta publicação preserva os arquivos já presentes na branch main, sem alterar os originais.


## Equipe responsável (Grupo 8)

Gabriel · Gabriela · Rodolfo · Tarsila · Thiago.
