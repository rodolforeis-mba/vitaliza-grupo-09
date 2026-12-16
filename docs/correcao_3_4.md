# Item 3.4: personas

Implementado por Gabriel em 12/12/2026, com apoio de IA. Revisão técnica: Gabriela Bueno, em comentário no PR #7 após o merge; a revisão apontou ajustes necessários nas taxas comparáveis e no desenho das ações.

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
- [x] Revisão técnica da Gabriela registrada no PR #7; os comentários foram incorporados ao relatório (taxas separadas por plano e ações tratadas como testes).
- [ ] Aprovação final do plano de produto, conteúdo e comunicação pelo grupo de Negócios.


## Evidência e escopo da revisão

A Gabriela executou os testes e o script com a base original e conferiu os agregados. Seu comentário no PR #7 não foi um review APPROVED: foi um review COMMENTED após o merge. Portanto, registramos a revisão técnica, mas não a tratamos como aprovação formal. As recomendações de intervenção devem permanecer hipóteses e ser testadas com controle; o efeito do contato humano do CS ainda não foi medido.
