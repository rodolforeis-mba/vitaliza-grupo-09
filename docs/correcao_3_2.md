# Correção 3.2: análise exploratória

Implementação de Rodolfo e ajustes de Gabriel em 10/12/2026, com apoio de IA. Revisão: Gabriela Bueno.

## Como executar
Da raiz do projeto, com os arquivos originais em `dados/brutos/`:
```sh
python -m unittest discover -s tests
python src/eda/eda_perfil_assinantes.py
```
Leva cerca de quatro minutos. As saídas são agregadas; dados individuais não vão para o Git.

## O que mudou na revisão

| Problema | Correção | Efeito |
| --- | --- | --- |
| "3x", "3 vezes" e "todos" viravam "não informado" | Usar o primeiro dígito; "todos" vira 7 | De 6.875 para 1.459 sem informação |
| "Fem" e "Masc" ficavam fora das categorias | Unificar as grafias | 2.809 pessoas reclassificadas |
| 73,9% dos objetivos ficavam sem classificação | Temas da Aula 5 e lista de respostas sem conteúdo | Todas as respostas úteis têm tema; 30,1% não têm resposta útil |
| Relógio sincronizado cruzado com treino, uma comparação circular | Usar o relógio cadastrado | Cruzamento válido |
| Relatório sem resultados | Executar e versionar tabelas, gráficos e leitura | Relatório completo |

## Checklist da revisão
- [x] Testes e script executados com os dados originais.
- [x] 14.319 contas únicas, mantidas em todas as junções.
- [x] Plano e canal pelos eventos: nenhuma conta sem evento anterior a 01/09.
- [x] Treinos válidos iguais aos da etapa 1 (243.580). Há uma cópia a menos (1.888 contra 1.889), sem efeito nesse total.
- [x] Gráficos conferidos e resultados interpretados no relatório.
- [x] Somente tabelas agregadas, sem textos originais nem identificadores.
- [x] Gabriel leu 200 objetivos classificados em 10/12 e não apontou correções.
- [x] O grupo aprova as três medidas propostas para o item 3.3: aplicadas no PR #4, aprovado pela Gabriela em 12/12 e integrado à main.
- [x] Revisão formal da Gabriela: [PR #3 aprovado em 10/12](https://github.com/rodolforeis-mba/vitaliza-grupo-09/pull/3#pullrequestreview-6291236799), com a reprodução das saídas e a conferência dos números do relatório.
