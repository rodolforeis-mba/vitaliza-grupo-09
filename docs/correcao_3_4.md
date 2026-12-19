# Item 3.4: personas

Implementado por Gabriel em 12/12/2026, com apoio de IA. Análise e aprovação: Gabriela Bueno.

## Como executar
Da raiz do projeto, com os arquivos originais em `dados/brutos/`:
```sh
python -m unittest discover -s tests
python src/segmentacao/kmeans_3_3.py   # gera os grupos, se ainda não existirem
python src/personas/personas_3_4.py
```

## Checklist da revisão
- [x] Testes e script executados com os dados originais.
- [x] 14.319 assinantes, todos com persona e com pagamento aprovado antes de 01/09.
- [x] Todas as 714 saídas com motivo identificado nos eventos de setembro.
- [x] Receita estimada (R$ 441,9 mil) próxima da receita líquida de setembro (R$ 436,4 mil).
- [x] Somente tabelas agregadas.
- [x] Ações propostas para cada persona: [revisão da Gabriela em 12/12](https://github.com/rodolforeis-mba/vitaliza-grupo-09/pull/7#pullrequestreview-6314829864) e aprovação em 18/12, com as ações alinhadas ao plano de intervenção (Board Deck, slide 3: personas; slide 5: segmento × persona).
