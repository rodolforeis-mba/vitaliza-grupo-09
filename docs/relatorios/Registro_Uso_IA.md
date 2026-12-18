# Registro de uso de IA · Anexo B do Board Deck

Este registro lista o que a IA propôs nas peças da entrega final e o que o grupo fez com cada proposta. Ele complementa as revisões registradas nos PRs do repositório e o [Diário de decisões](Diario_Decisoes.md).

**Ferramenta:** Claude Code com o modelo Claude Opus 5.5, usado no repositório. Os commits feitos com a ferramenta têm a linha `Co-Authored-By: Claude`.

**O que fica de fora:** este registro não reproduz conversas inteiras. Cada linha cita o trecho da proposta e aponta o PR ou o arquivo em que o resultado aparece.

| # | Peça | O que a IA propôs (trecho) | O que o grupo fez | Por quê | Onde conferir |
|---|---|---|---|---|---|
| 1 | Modelo e regra de contato | "Contatar pela capacidade do mês: os 1.500 maiores scores do mensal no WhatsApp e até 300 anuais no CS." | **Manteve.** | Os tetos do case limitam quantas pessoas recebem contato. Um corte fixo no score não respeita esses tetos. | PR 11; `src/modelo/regra_contato.json` |
| 2 | Amostra pública do app | "Mostrar assinantes reais, sem ID e com valores arredondados." | **Descartou.** Trocou por 135 linhas sintéticas. | A revisão do PR 12 identificou combinações que poderiam reidentificar pessoas. O repositório é público. | PR 12; `src/app/amostra.py` |
| 3 | Mensagens do app | "Gerar as duas variantes pela API do Claude Haiku 5.5 a cada pessoa." | **Mudou.** As mensagens foram pré-geradas e salvas no app. | O professor de Tecnologia dispensou a chamada à API. O prompt e a validação continuam no código. | Diário, entrada 3; `src/app/demonstracao/mensagens.json` |
| 4 | Simulador | "Tirar a cobrança recusada do simulador, porque o peso no modelo tem sinal trocado." | **Manteve**, sem retreinar o modelo. | O treino só tem 238 casos. No teste, quem teve recusa saiu mais (19,6% contra 10,7%). | Diário, entrada 2 |
| 5 | Oferta por persona (D4) | "Um desafio por perfil: ao ar livre, em casa ou na academia, de boas-vindas e de recomeço." | **Manteve** em 17/12. | O mesmo desafio para todos ignora as personas. O desafio de recomeço é curto porque um desafio longo pesa para quem está parado. | Diário, entrada 7; PR 12 |
| 6 | Planilha de ROI | "Cenários pelo intervalo de 95% da campanha de agosto: −1,0, −3,5 e −5,9 pp." | **Manteve os cenários**, com premissas explicitadas. | O intervalo vem de um teste com controle. A planilha foi gerada de novo a partir do script atual e conferida no Excel em 17/12: 110 fórmulas, sem erro. | PR 13; `saidas/roi/Vitaliza_ROI.xlsx` |
| 7 | Board Deck | Redação dos slides, comparação dos caminhos e exemplos para demonstrar a regra. | **Mudou e integrou em 18/12.** Os exemplos sintéticos do A2 deram lugar a três clientes reais de 30/09, por decisão do grupo (o guia pede clientes reais); a amostra do app continua sintética. | O guia do Board Deck exige três clientes reais com score e decisão. Os números do deck foram conferidos contra os CSVs citados nas notas de cada slide. | PR 14 e PR da revisão final; notas "Onde está cada número" |
| 8 | Segmentação (item 3.3) | "Três medidas para o K-Means: treinos válidos (raiz), parcela ao ar livre e tempo de assinatura (log); K = 4." | **Manteve** em 12/12, depois de comparar K de 2 a 8. | Separa ar livre de ambiente fechado, como pediu a devolutiva, sem repetir medidas de frequência. | `decisoes.md` (10/12 e 12/12); `Segmentacao_KMeans_3_3.md` |
| 9 | Modelo de saída | "Treino no retrato de 31/05 e teste em 31/07; regressão logística no lugar do Random Forest." | **Manteve.** | Os dois empatam na AUC (diferença de −0,003 a +0,003); a logística mostra o peso de cada fator, que o app usa para explicar o risco. | `Modelo_Preditivo.md`, "Comparação dos modelos" |
| 10 | Persona de 30/09 | "Aplicar o K-Means de 01/09 à base de 30/09, sem treinar de novo." | **Manteve** em 18/12. | Pedido da devolutiva 3.3. O ajuste refeito reproduz os 14.319 grupos de 01/09; o público de cada canal não mudou. | `decisoes.md` (18/12); `src/segmentacao/classificar_3009.py` |
| 11 | Calibração do score | "Opção A: não recalibrar; usar o score para ordenar e a taxa observada para volume. Opção B: calibrar." | **Escolheu a opção A.** | A opção B mudaria o piloto do anual, o ROI e o deck a dois dias da entrega. | `Modelo_Preditivo.md`, "Onde o modelo erra" |
| 12 | Revisão final (18/12) | "Medir o corte e o KPI só no público que recebe contato; separar custo por ciclo e por mês; mostrar o churn mensal." | **Manteve.** O custo e o ROI não mudaram; mudaram a precisão mostrada (18,7% no WhatsApp), a retenção (88,9% → 92,4%) e o uso do orçamento (3,4%). | Na base toda, precisão e AUC ficavam infladas por quem já desligou a renovação. | `corte_contatavel.csv`; `Vitaliza_ROI.xlsx` |
| 13 | Diagnóstico e plano em ondas | "Decompor a alta do churn por mês e grupo (preço, aniversário do anual, GPS no Android) e usar o saldo em duas ondas em piloto, com efeito mínimo para escalar." | **Manteve.** O grupo pediu a análise e as ondas; a IA propôs o método e os gatilhos. | A decomposição fecha com a diferença oficial (1,01 pp) e cada causa tem um grupo de comparação. As ondas 2 e 3 usam efeitos a testar, com perda máxima conhecida. | `Diagnostico_Causas_Churn.md`; `Vitaliza_ROI.xlsx`, aba Plano em ondas |

## Como o grupo conferiu

- Os números do deck devem ser rastreáveis aos relatórios e CSVs citados no rodapé de cada slide. O script do deck não calcula nada novo.
- A tela do app usa dados sintéticos. Os três clientes do anexo A2 são reais, mas a mensagem mostrada foi escrita para um perfil sintético igual, porque não houve chamada à API.
- A IA não decidiu nenhum item sozinha. As decisões D1 a D4 foram aprovadas pelo grupo em 17/12 (Diário, entradas 4 a 7).
