# Correção 3.2 — análise exploratória

Plano aprovado por Rodolfo nesta conversa; implementação assistida por IA. Revisora solicitada: Gabriela Bueno. Sem merge até validação e aprovação.

## Executar
Da raiz, com dependências do projeto e seis arquivos originais em dados/brutos/ (usuarios.csv, assinaturas.csv, eventos_assinatura.csv, onboarding.csv, uso_mensal.csv, atividades.parquet):
```sh
python -m unittest discover -s tests
python src/eda/eda_perfil_assinantes.py
```
Saídas agregadas em saidas/eda/perfil_assinantes/. Não versionar brutos nem tabelas individuais. O script não usa K-Means nem churn.

## Checklist da revisão
- [ ] Executar testes unitários e script completo com dados originais.
- [ ] Confirmar 14.319 contas únicas e cardinalidade de cada junção.
- [ ] Conferir plano e canal históricos, ausência de eventos e limites do cadastro de 01/10.
- [ ] Conferir distribuição de idade, região, plano, aquisição, relógio, objetivos e nível.
- [ ] Revisar classificação temática do onboarding em amostra local, sem divulgar textos.
- [ ] Conferir totais, percentuais, denominadores e ausências.
- [ ] Validar pareamento dos treinos e comparar com regra anterior, inclusive bordas de julho/agosto; diferença precisa ser explicada.
- [ ] Conferir zeros, ausência de registro, exposição de novos assinantes e outdoor indefinido.
- [ ] Inspecionar gráficos, correlações, assimetrias, extremos e redundâncias; justificar candidatas com números.
- [ ] Revisar privacidade de categorias/pequenas células antes de versionar agregados.
- [ ] Versionar somente saídas agregadas revisadas, completar relatório e registrar contagens reais em decisoes.md.
- [ ] Registrar revisão formal no PR; não integrar se divergências estiverem abertas.

## Limites
Base original indisponível na sessão de implementação. Testes adicionados ainda precisam de execução; nenhum gráfico ou indicador novo é declarado validado. Pareamento de treinos é uma implementação candidata da regra da etapa 1, que exige reconciliação. O item 3.3 não foi iniciado.
