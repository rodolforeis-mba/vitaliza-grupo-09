# Item 3.3: segmentação por K-Means

Implementado por Gabriel em 12/12/2026, com apoio de IA. Análise e aprovação: Gabriela Bueno.

## Como executar
Da raiz do projeto, com os arquivos originais em `dados/brutos/`:
```sh
python -m unittest discover -s tests
python src/segmentacao/kmeans_3_3.py
```
Leva cerca de seis minutos, porque também reproduz o K-Means da etapa 1 para comparação.

## Checklist da revisão
- [x] Testes e script executados com os dados originais.
- [x] 14.319 assinantes, todos com grupo; 13.192 no K-Means e 1.127 no grupo Sem treino.
- [x] Medidas aprovadas pelo grupo, sem saída nem dados de setembro.
- [x] K escolhido pelas quatro lentes; tabela em `saidas/segmentacao/escolha_k.csv`.
- [x] Estabilidade, sensibilidade à tendência e comparação com a etapa 1.
- [x] Saída de setembro cruzada só depois de formar os grupos, separando a renovação desligada.
- [x] Somente tabelas agregadas, sem identificadores.
- [x] Análise e aprovação da Gabriela, inclusive dos nomes dos grupos (review APPROVED no PR #4, em 12/12/2026).


## Evidência de revisão

A revisão formal de Gabriela Bueno está registrada no PR #4 como **APPROVED**. A revisora executou 10 testes, rodou o script com a base original, confirmou 14.319 assinantes classificados (13.192 no K-Means e 1.127 em Sem treino), comparou as tabelas regeneradas e avaliou K = 4, a separação de Sem treino, a exclusão da tendência, os nomes e a diferença de fuso (453 versus 452). A aprovação cobre o item 3.3 nessa coorte; não significa que a base ativa de 30/09 já esteja classificada.
