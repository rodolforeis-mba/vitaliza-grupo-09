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
- [x] Análise e aprovação da Gabriela, inclusive dos nomes dos grupos: [PR #4 aprovado em 12/12](https://github.com/rodolforeis-mba/vitaliza-grupo-09/pull/4#pullrequestreview-6314552166), com o ajuste do texto sobre a escolha do K.
