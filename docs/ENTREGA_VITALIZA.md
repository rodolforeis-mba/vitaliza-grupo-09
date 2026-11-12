# Vitaliza | Grupo 8 | Entrega de análise exploratória, K-Means e retenção

## Acesso à apresentação

**[Abrir HTML interativo](saidas/dashboard/Vitaliza_Relatorio_Final_Interativo.html)**

O relatório é autônomo e pode ser aberto localmente no navegador após baixar o arquivo. Os filtros e gráficos não dependem de serviços externos.

## Estrutura publicada

- `docs/relatorios/`: relatórios técnicos das etapas 1, 2 e 3.
- `saidas/dashboard/`: HTML final e agregados do relatório.
- `saidas/etapa2/`: métricas de seleção de K e perfis médios dos cinco clusters.
- `saidas/etapa3/`: indicadores agregados de churn, plano, canal, tempo de assinatura, renovação, campanha e demais análises.
- `src/etapa1/`: scripts de auditoria e validações associados à preparação de dados.
- `docs/`: enunciado e dicionário de dados originais, já existentes no repositório.

## Complementos de 11/11/2026

- **Mini deck executivo:** [`saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx`](saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx), 10 slides, gerado por `src/apresentacao/mini_deck.py`.
- **Distribuições e correlação com o churn:** `saidas/eda/` (7 gráficos e `eda_correlacao.md` com a pergunta que cada gráfico responde), gerados por `src/eda/eda_correlacao.py`.
- **Reprodução da etapa 2:** `src/etapa2/kmeans_reproducao.py` refaz a coorte de 01/09 e o K-Means K=5 a partir de `dados/brutos/` e confere tamanhos, churn e inércia com o publicado.
- **Decisões técnicas:** registradas no `decisoes.md` (11/11/2026).

Ordem para reproduzir: `python src/etapa2/kmeans_reproducao.py`, depois `python src/eda/eda_correlacao.py` e `python src/apresentacao/mini_deck.py`.

## Metodologia

Corte de negócio: **30/09/2026**. Coorte do modelo: **14.319 assinantes elegíveis em 01/09/2026**. Foram identificados cinco clusters com K-Means, a partir de atributos disponíveis antes de setembro. O desfecho posterior de churn não foi utilizado como variável de treinamento.

### Ressalvas

- O líquido de setembro **R$ 436.442** foi extraído do material da aula e não recalculado independentemente a partir das regras de tarifa.
- Os resultados de churn e das campanhas por segmento são descrições observacionais; não representam efeitos causais por si só.
- Dados brutos, identificadores individuais, arquivos processados por cliente e bases de treino não são publicados neste repositório por privacidade e tamanho; permanecem no data room privado.

## Reprodução

Os scripts disponíveis em `src/etapa1/` pressupõem os arquivos do data room na pasta local `vitaliza_brutos/`. Para recomputar integralmente as etapas 2 e 3, é necessário usar os scripts e pacotes de trabalho completos preservados fora do Git. Os artefatos agregados aqui publicados permitem auditar os resultados apresentados, mas não substituem esses arquivos privados.

Esta publicação preserva os arquivos já presentes na branch main, sem alterar os originais.


## Equipe responsável (Grupo 8)

Gabriel · Gabriela · Rodolfo · Tarsila · Thiago.
