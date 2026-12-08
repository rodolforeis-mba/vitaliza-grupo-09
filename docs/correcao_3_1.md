# Correção 3.1 — preparação dos dados

Plano aprovado por Rodolfo em 08/12/2026. Implementação assistida por IA; revisão humana e execução com a base original ainda pendentes.

## Execução a partir da raiz
Instale as dependências e disponibilize os arquivos originais em `dados/brutos/` (incluindo `pagamentos.csv`, nome do dicionário). Não publique dados individuais.

```sh
python -m unittest discover -s tests
python src/etapa1/auditoria_vitaliza_etapa1.py
python src/etapa1/vitaliza_etapa1_continuacao.py
python src/etapa1/vitaliza_etapa1_validacao_final.py
python src/validacao/recalculo_valores.py
```

Os registros de pagamentos marcados e os indicadores da etapa 1 ficam em dados/processados/etapa1/. A série agregada de receita bruta e líquida por mês fica em saidas/validacao/receita_mensal_sem_duplicidades.csv. Não há alteração dos brutos. Os valores líquidos seguem a regra de taxas já versionada; estornos e chargebacks permanecem fora dessa métrica conforme a definição anterior.

## Checklist do revisor
- [ ] Executar testes unitários.
- [ ] Conferir identificação por e-mail, inclusive conta interna em plano pago.
- [ ] Conferir 1.941 aprovações duplicadas no histórico e 93 em setembro.
- [ ] Conferir 14.319 assinantes em 01/09 e 714 saídas em setembro.
- [ ] Conferir referências anteriores de 9.383 pares de treinos e 606 idades impossíveis; não foram alteradas as regras de treino/idade neste PR.
- [ ] Conferir receitas mensais e diferenças, sem publicar dados individuais.
- [ ] Confirmar caminhos em ambiente independente e registrar resultados reais em decisoes.md.
- [ ] Revisar o diff antes de aprovar; não integrar se houver divergências não justificadas.

Referências numéricas acima são da avaliação e da entrega anterior, não resultados novos. A clusterização não foi refeita; apenas seu filtro de elegibilidade foi alinhado. Relatórios históricos permanecem como publicados até validação e atualização em etapas posteriores.
