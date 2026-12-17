# Diário de decisões do plano de retenção

As decisões que definem o plano final, com as opções consideradas, a escolha e a evidência. Decisões de limpeza de dados estão em [`decisoes.md`](../../decisoes.md).

| # | Data | Decisão | Escolha |
| --- | --- | --- | --- |
| 1 | 16/12/2026 | O que o modelo prevê | Saída em 60 dias, para todos os pagantes |
| 2 | 16/12/2026 | Cobrança recusada no simulador do app | Fora do simulador; limitação documentada |
| 3 | 16/12/2026 | Uso da API de IA na entrega | Mensagens geradas com antecedência; app sem chave |
| 4 | 17/12/2026 | D1. Agir no cancelamento ou antes | Antes, pelo score de risco (Caminho B) |
| 5 | 17/12/2026 | D2. Contatar quem já desligou a renovação | Não contatar |
| 6 | 17/12/2026 | D3. Contatar os Frequentes ao ar livre | Só os mensais; anuais só no piloto do CS |
| 7 | 17/12/2026 | D4. Que oferta cada segmento recebe | Um desafio por perfil, sempre com grupo de controle |

## 1. O que o modelo prevê

- **Opções:** saída no mês seguinte; saída em 60 dias; desligamento da renovação.
- **Escolha:** saída efetiva em 60 dias, para todos os pagantes. Treino com o retrato de 31/05/2026 e teste com o de 31/07/2026.
- **Por quê:** 60 dias cobrem um ciclo do mensal e dão tempo de agir antes da cobrança. O anual só sai no aniversário, então a situação do contrato entra como variável.
- **Evidência:** [`Modelo_Preditivo.md`](Modelo_Preditivo.md).
- **Quem:** Tecnologia, aprovado pelo grupo no PR 11.

## 2. Cobrança recusada no simulador do app

- **Opções:** manter a opção no simulador; retreinar o modelo sem a variável; tirar a opção e documentar.
- **Escolha:** tirar a opção do simulador e registrar a limitação. O modelo não foi retreinado.
- **Por quê:** no modelo, a recusa reduz o risco, mas no teste os mensais com recusa saíram mais (19,6% contra 10,7%). O treino só tem 238 casos. O simulador mostraria um efeito na direção errada.
- **Evidência:** [`Modelo_Preditivo.md`](Modelo_Preditivo.md), seção de limitações.
- **Quem:** Tecnologia.

## 3. Uso da API de IA na entrega

- **Opções:** chamar a API do Claude Haiku 5.5 para gerar as variantes; gerar as mensagens antes e salvá-las no app.
- **Escolha:** 72 textos pré-gerados, duas variantes para cada uma das 36 pessoas sintéticas da amostra com contato. O app abre sem chave; a geração ao vivo é opcional e só aparece quando há chave.
- **Por quê:** o professor de Tecnologia informou que a entrega não precisa da API e que o foco é o caminho dos dados até a ação. O prompt e a validação do app são os mesmos.
- **Evidência:** [`App_Mensagens.md`](App_Mensagens.md). A estimativa de custo do ROI considera uma chamada de geração por pessoa, que retorna duas variantes; o volume de tokens é uma premissa, não uma medição de uso real.
- **Quem:** Tecnologia, com a orientação do professor (16 e 17/12).

## 4. D1. Agir no cancelamento ou antes

- **Opções:** Caminho A, oferta na tela de cancelamento; Caminho B, contato antes, para quem o modelo aponta risco.
- **Escolha:** Caminho B.
- **Por quê:** a tela de cancelamento só alcança quem paga pelo site, cerca de 30% da base. Quem assina pela loja cancela na App Store ou no Google Play, fora do app.
- **Evidência:** canal de pagamento em `pagamentos.csv`; [`Vitaliza_ROI.xlsx`](../../saidas/roi/Vitaliza_ROI.xlsx).
- **Quem:** grupo.

## 5. D2. Contatar quem já desligou a renovação

- **Opções:** ligação do CS, como sugeriam as personas; não contatar, como define a regra do app.
- **Escolha:** não contatar as 2.250 pessoas com a renovação desligada em 30/09.
- **Por quê:** na campanha de agosto, quem já tinha desligado a renovação saiu em cerca de 29% dos casos, com ou sem mensagem. O efeito do CS não foi medido, e cada atendimento custa R$ 18.
- **Evidência:** [`Uplift_Campanha_Agosto.md`](Uplift_Campanha_Agosto.md), tabela "Quem já tinha decidido sair".
- **Quem:** grupo.

## 6. D3. Contatar os Frequentes ao ar livre

- **Opções:** não contatar ninguém do grupo, como dizia a persona; contatar só os mensais.
- **Escolha:** contatar só os mensais com a renovação ligada. Os anuais ficam sem contato, salvo os que entram no piloto do CS.
- **Por quê:** os mensais desse grupo saem 5,7% ao mês, e o desafio reduziu a saída do mensal na campanha. No anual, a mensagem não reduziu a saída e o cupom aumentou o desligamento da renovação.
- **Evidência:** [`Uplift_Campanha_Agosto.md`](Uplift_Campanha_Agosto.md); [`Personas_3_4.md`](Personas_3_4.md).
- **Quem:** grupo.

## 7. D4. Que oferta cada segmento recebe

- **Opções:** o mesmo desafio de 6 semanas para todos os mensais; um desafio por perfil.
- **Escolha:** um desafio por perfil, sempre com grupo de controle:

| Persona | Desafio |
| --- | --- |
| Frequentes e Esporádicos ao ar livre | Desafio de 6 semanas ao ar livre |
| Treino em ambiente fechado | Desafio de 6 semanas na academia ou em casa |
| Novos e Novo em setembro | Desafio de boas-vindas: primeiras 4 semanas guiadas |
| Sem treino | Desafio de recomeço: 2 treinos curtos por semana |

- **Por quê:** a rubrica penaliza oferta única, e o desafio funciona melhor quando conversa com o treino da pessoa. Para quem não treina, um desafio longo tende a ser demais. O desafio não tem custo direto, então a escolha não muda o ROI.
- **Limite:** a campanha mediu um desafio único. O controle de cada perfil vai mostrar se o efeito muda.
- **Quem:** grupo.
