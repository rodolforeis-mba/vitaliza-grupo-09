# Registro de uso de IA · Anexo B do Board Deck

Este registro lista o que a IA propôs nas peças da entrega final e o que o grupo fez com cada proposta. Ele complementa o registro de evidências dos PRs (`docs/registro_uso_ia.md`, no PR de correções finais) e o [Diário de decisões](Diario_Decisoes.md).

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
| 7 | Board Deck | Redação dos slides, comparação dos caminhos e exemplos para demonstrar a regra. | **Em revisão.** Os exemplos de assinantes reais foram substituídos por casos sintéticos ilustrativos; os números e as fontes ainda precisam de conferência final. | O repositório é público. A apresentação não deve incluir linhas de arquivos de assinaturas nem combinações de atributos de clientes reais. | `src/apresentacao/board_deck.py`; PR 14 |

## Como o grupo conferiu

- Os números do deck devem ser rastreáveis aos relatórios e CSVs citados no rodapé de cada slide. O script do deck não calcula nada novo.
- A demonstração visual usa dados sintéticos. Não deve ser interpretada como evidência de resultado com clientes reais.
- A IA não decidiu nenhum item sozinha. As decisões D1 a D4 foram aprovadas pelo grupo em 17/12 (Diário, entradas 4 a 7).
