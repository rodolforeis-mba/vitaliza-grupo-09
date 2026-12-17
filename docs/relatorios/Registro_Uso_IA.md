# Registro de uso de IA · Anexo B do Board Deck

Este registro lista o que a IA propôs nas peças da entrega final e o que o grupo fez com cada proposta. Ele complementa o registro de evidências dos PRs (`docs/registro_uso_ia.md`, no PR de correções finais) e o [Diário de decisões](Diario_Decisoes.md).

**Ferramenta:** Claude Code com o modelo Claude Opus 5.5, usado no repositório. Os commits feitos com a ferramenta têm a linha `Co-Authored-By: Claude`.

**O que fica de fora:** este registro não reproduz conversas inteiras. Cada linha cita o trecho da proposta e aponta o PR ou o arquivo em que o resultado aparece.

| # | Peça | O que a IA propôs (trecho) | O que o grupo fez | Por quê | Onde conferir |
|---|---|---|---|---|---|
| 1 | Modelo e regra de contato | "Contatar pela capacidade do mês: os 1.500 maiores scores do mensal no WhatsApp e até 300 anuais no CS." | **Manteve.** | Os tetos do case limitam quantas pessoas recebem contato. Um corte fixo no score não respeita esses tetos. | PR 11 (aprovado); `src/modelo/regra_contato.json` |
| 2 | Amostra pública do app | "Mostrar assinantes reais, sem ID e com valores arredondados." | **Descartou.** Trocou por 135 linhas sintéticas. | Na revisão do PR 12, o Thiago achou combinações únicas que identificavam pessoas. O repositório é público. | PR 12; `src/app/amostra.py` |
| 3 | Mensagens do app | "Gerar as duas variantes pela API do Claude Haiku 5.5 a cada pessoa." | **Mudou.** As mensagens foram escritas antes, com o mesmo prompt, e salvas no app. | O professor de Tecnologia dispensou a chamada à API. O prompt e a validação continuam no código. | Diário, entrada 3; `src/app/demonstracao/mensagens.json` |
| 4 | Simulador | "Tirar a cobrança recusada do simulador, porque o peso no modelo tem sinal trocado." | **Manteve**, sem retreinar o modelo. | O treino só tem 238 casos. No teste, quem teve recusa saiu mais (19,6% contra 10,7%). | Diário, entrada 2 |
| 5 | Oferta por persona (D4) | "Um desafio por perfil: ao ar livre, em casa ou na academia, de boas-vindas e de recomeço." | **Manteve** em 17/12. | O mesmo desafio para todos ignora as personas. O desafio de recomeço é curto porque um desafio longo pesa para quem está parado. | Diário, entrada 7; PR 12 |
| 6 | Planilha de ROI | "Cenários pelo intervalo de 95% da campanha de agosto: −1,0, −3,5 e −5,9 pp." | **Manteve.** O grupo conferiu as 100 fórmulas no Excel. | O intervalo vem de um teste com controle. Um cenário inventado não teria fonte. | PR 13; `saidas/roi/Vitaliza_ROI.xlsx` |
| 7 | Board Deck | Redação dos slides, a escolha dos três clientes e, no slide 4, comparar o corte padrão de 50% com o corte pela capacidade. | **Em revisão.** O grupo confere os números. | O grupo não tem registro da frase de 24/11 nem do corte defendido antes de 26/11. A comparação usa o teste de 31/07: com 50%, 781 dos 836 contatados já tinham desligado a renovação. | `src/apresentacao/board_deck.py` |

## Como o grupo conferiu

- Os números do deck vêm dos relatórios e CSVs citados no rodapé de cada slide. O script do deck não calcula nada novo.
- As mensagens do anexo A2 passaram pela mesma validação do app: limite de caracteres e termos proibidos.
- A IA não decidiu nenhum item sozinha. As decisões D1 a D4 foram aprovadas pelo grupo em 17/12 (Diário, entradas 4 a 7).
