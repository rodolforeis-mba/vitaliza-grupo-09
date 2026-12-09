# Correção 3.1 — preparação dos dados

Plano aprovado por Rodolfo em 08/12/2026. Implementação assistida por IA. Revisado e executado com a base original por Gabriel em 08/12/2026 (seção "Revisão" abaixo).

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
- [x] Executar testes unitários (2 de 2 passam).
- [x] Conferir identificação por e-mail, inclusive conta interna em plano pago.
- [x] Conferir 1.941 aprovações duplicadas no histórico e 93 em setembro.
- [x] Conferir 14.319 assinantes em 01/09 e 714 saídas em setembro.
- [x] Conferir 606 idades impossíveis. Os 9.383 pares de treinos não foram reconferidos: a regra de treinos não mudou neste PR.
- [x] Conferir receitas mensais e diferenças, sem publicar dados individuais.
- [x] Confirmar caminhos em ambiente independente e registrar resultados reais em decisoes.md.
- [x] Revisar o diff antes de aprovar; não integrar se houver divergências não justificadas.

Os números do checklist foram conferidos na execução de 08/12. A clusterização não foi refeita; apenas seu filtro de elegibilidade foi alinhado. Relatórios históricos permanecem como publicados até validação e atualização em etapas posteriores.

## Revisão (Gabriel, 08/12/2026)

Escopo: só o item 3.1 da devolutiva. Execução no Ubuntu (Python 3.14, `.venv` do projeto), a partir da raiz, com os dados brutos originais.

**Resultados da execução**

| Conferência | Resultado |
| --- | --- |
| Testes unitários | 2 de 2 passam |
| Contas de teste pelo domínio `@vitaliza.com.br` | 60, as mesmas 60 cortesias; nenhuma em plano pago |
| Coorte de 01/09 e saídas de setembro | 14.319 e 714, sem mudança |
| Aprovações duplicadas | 1.941 no histórico, 93 em setembro |
| Receita líquida de setembro | R$ 436.442,35, sem mudança |
| K-Means K=5 | Igual ao publicado (inércia 34.532, mesmos tamanhos de cluster) |
| Valores de referência | 38 de 39 conferem; a ressalva da base da campanha (14.122 contra 14.120) já existia |
| Caminhos | Nenhum `/mnt/data` restante em `src/`; os cinco scripts rodam sem erro |

**O que a revisão identificou e ajustou**

1. As linhas de 08/12 do `decisoes.md` estavam com "a confirmar" na quantidade de linhas afetadas. Foram trocadas pelos resultados da execução (60, 1.941 e 0) e pelo responsável pela revisão.
2. Uma linha em branco antes das linhas novas tirava essas linhas da tabela do `decisoes.md`. A linha foi removida.
3. As saídas geradas pelo código novo não estavam no PR. Foram versionadas `saidas/validacao/valores_recalculados.csv` (com a conferência das 1.941) e `saidas/validacao/receita_mensal_sem_duplicidades.csv`.
4. O `recalculo_valores.py` chamava de "cortesias" as linhas retiradas. A mensagem passou a dizer "contas de teste ou planos não pagantes".
5. O `auditoria_vitaliza_etapa1.py` soma as aprovadas de setembro sem retirar as duplicatas. É um inventário bruto, então a soma ficou rotulada como tal e aponta para a receita oficial.

**Fora do escopo deste PR:** o texto sobre as taxas em `vitaliza_etapa1_validacao_final.py` e a receita líquida dos relatórios (item 1.3 da devolutiva).
