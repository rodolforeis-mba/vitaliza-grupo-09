# Diário de decisões do plano de retenção

As decisões que definem o plano final, com as opções consideradas, a escolha e a evidência. Decisões de limpeza de dados estão em [`decisoes.md`](../../decisoes.md).

| # | Data | Decisão | Escolha |
| --- | --- | --- | --- |
| 0a | 08/12/2026 | Personas depois da devolutiva | Ar livre separado de ambiente fechado; risco medido pelo modelo |
| 0b | 12/12/2026 | Como medir o efeito da campanha de agosto | Pelo sorteio (ITT) dos 14.120, não por quem abriu |
| 0c | 12/12/2026 | CS no anual | Piloto com controle e efeito zero no ROI |
| 1 | 16/12/2026 | O que o modelo prevê | Saída em 60 dias, para todos os pagantes |
| 2 | 16/12/2026 | Cobrança recusada no simulador do app | Fora do simulador; limitação documentada |
| 3 | 16/12/2026 | Uso da API de IA na entrega | Mensagens geradas com antecedência; app sem chave |
| 4 | 17/12/2026 | D1. Agir no cancelamento ou antes | Antes, pelo score de risco (Caminho B) |
| 5 | 17/12/2026 | D2. Contatar quem já desligou a renovação | Sem desafio na onda 1; religação só em piloto (ondas 2 e 3, entrada 9) |
| 6 | 17/12/2026 | D3. Contatar os Frequentes ao ar livre | Só os mensais; anuais só no piloto do CS |
| 7 | 17/12/2026 | D4. Que oferta cada segmento recebe | Um desafio por perfil, sempre com grupo de controle |
| 8 | 17/12/2026 | Revisão final: corte, KPI e persona de 30/09 | Corte e KPI medidos no público contatado; persona pelo K-Means aplicado a 30/09 |
| 9 | 17/12/2026 | Causas da alta e uso do saldo | Três choques explicam a alta; o saldo financia duas ondas em piloto, que só escalam se se pagarem |
| 10 | 17/12/2026 | Coerência do deck e cliente real no app | Renovação desligada: fora do desafio, só pilotos de religação; mensagem e tela do app para um dos três clientes reais |

## 0. Antes das decisões D1 a D4: a trajetória

- **08/12 · Devolutiva da etapa 1.** As 4 personas de K=5 misturavam quem já tinha desligado a renovação (452 das 714 saídas de setembro). **Escolha:** refazer o K-Means com três medidas que separam ar livre de ambiente fechado e deixar o risco para o modelo de 60 dias. **Evidência:** [`Segmentacao_KMeans_3_3.md`](Segmentacao_KMeans_3_3.md). **Quem:** grupo.
- **12/12 · Efeito da campanha.** **Opções:** comparar quem abriu a mensagem com quem não abriu; comparar pelo sorteio. **Escolha:** pelo sorteio dos 14.120 (ITT), porque quem abre já é diferente de quem não abre. O efeito do desafio no mensal (−3,5 pp, de −1,0 a −5,9) virou a premissa do ROI. **Evidência:** [`Uplift_Campanha_Agosto.md`](Uplift_Campanha_Agosto.md). **Quem:** grupo.
- **12/12 · Conversa com a Profa. Natália** na aula presencial de sábado, como orientação de mentoria do Board Deck.
- **12/12 · CS no anual.** A primeira versão do ROI contava o anual como ganho reservado ao CS. **Escolha:** depois da revisão do PR 6, o CS no anual virou piloto com controle e efeito zero no ROI, porque o cupom aumentou o desligamento da renovação no anual (+3,5 pp): o risco de "acordar" quem estava quieto. **Evidência:** [`ROI_Plano_Retencao.md`](ROI_Plano_Retencao.md). **Quem:** grupo, na revisão do PR 6.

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
- **Por quê:** o professor de Tecnologia, Prof. Cesar, informou em aula que a entrega não precisa da API e que o foco é o caminho dos dados até a ação. O prompt e a validação do app são os mesmos.
- **Evidência:** [`App_Mensagens.md`](App_Mensagens.md). A estimativa de custo do ROI considera uma chamada de geração por pessoa, que retorna duas variantes; o volume de tokens é uma premissa, não uma medição de uso real.
- **Quem:** Tecnologia, com a orientação do Prof. Cesar (16 e 17/12).

## 4. D1. Agir no cancelamento ou antes

- **Opções:** Caminho A, oferta na tela de cancelamento; Caminho B, contato antes, para quem o modelo aponta risco.
- **Escolha:** Caminho B.
- **Por quê:** a tela de cancelamento só alcança quem paga pelo site, cerca de 30% da base. Quem assina pela loja cancela na App Store ou no Google Play, fora do app.
- **Evidência:** canal de pagamento em `pagamentos.csv`; [`Vitaliza_ROI.xlsx`](../../saidas/roi/Vitaliza_ROI.xlsx).
- **Quem:** grupo.

## 5. D2. Contatar quem já desligou a renovação

- **Opções:** ligação do CS, como sugeriam as personas; não contatar, como define a regra do app.
- **Escolha:** as 2.250 pessoas com a renovação desligada em 30/09 ficam fora do desafio na onda 1. Depois, a entrada 9 abriu só pilotos de religação para quem vence em até 60 dias (ondas 2 e 3), com controle e efeito mínimo para escalar.
- **Por quê:** na campanha de agosto, quem já tinha desligado a renovação saiu em cerca de 29% dos casos, com ou sem mensagem. O efeito do CS não foi medido, e cada atendimento custa R$ 18.
- **As taxas do mesmo grupo:** 28,6% é a saída na janela da campanha (10/08 a 30/09); 32,3% é a saída em 60 dias no teste, misturando quem vence antes e depois; 96% a 99% é só de quem vence nos 60 dias seguintes. Por isso a oferta de religação, e não o desafio, é o que se testa nesse grupo.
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
| Novos (inclui quem entrou em setembro) | Desafio de boas-vindas: primeiras 4 semanas guiadas |
| Sem treino | Desafio de recomeço: 2 treinos curtos por semana |

- **Por quê:** a rubrica penaliza oferta única, e o desafio funciona melhor quando conversa com o treino da pessoa. Para quem não treina, um desafio longo tende a ser demais. O desafio não tem custo direto, então a escolha não muda o ROI.
- **Limite:** a campanha mediu um desafio único. O controle de cada perfil vai mostrar se o efeito muda.
- **Quem:** grupo.

## 8. Revisão final: corte, KPI e persona de 30/09

- **Opções:** manter precisão, recall e AUC da base toda (55,6%, 68,1% e 0,926); medir no público que recebe contato.
- **Escolha:** medir no público contatado. No teste, os 1.500 maiores scores do mensal com renovação ligada saíram 18,7%, contra 11,1% desse mensal (lift de 1,7x; AUC de 0,66). O KPI de retenção passa a usar 11,1% como base do controle (88,9% → 92,4% no cenário base). A persona passa a ser a de 30/09, pelo K-Means de 01/09 aplicado a agosto e setembro.
- **Por quê:** quem já desligou a renovação não recebe contato (D2), mas inflava a precisão: 96% dos 600 maiores scores já tinham desligado. O controle do plano é sorteado entre mensais com a renovação ligada, não no mensal inteiro.
- **O que não mudou:** custo (R$ 2.730), ROI (0,8x, 5,3x e 9,6x) e público por canal (1.500, 4.013, 108 e 702).
- **Evidência:** [`corte_contatavel.csv`](../../saidas/modelo/corte_contatavel.csv); [`Modelo_Preditivo.md`](Modelo_Preditivo.md); `decisoes.md` (17/12).
- **Quem:** grupo, a partir da revisão de Negócios e Tecnologia de 17/12.

## 9. Causas da alta e uso do saldo

- **Pergunta do grupo:** por que o churn subiu, e como usar o saldo do orçamento para reduzir mais o churn, começando por quem é mais fácil de reter.
- **Opções para o saldo:** gastar o saldo em cupom para todos os mensais; manter só a onda 1; acrescentar ondas por ordem de dificuldade, cada uma com piloto e gatilho.
- **Escolha:** ondas em piloto.
  - **Onda 2:** mensal que acabou de desligar recebe WhatsApp com a oferta de religar e ganhar 30% por 3 meses.
  - **Onda 3:** anual desligado perto do vencimento recebe uma ligação do CS com 1 mês grátis para religar.

  Cada onda escala só acima do efeito mínimo para se pagar (1,9 pp e 10,6 pp de religação a mais que o controle).
- **Por quê:**
  - Cupom para todos estoura o orçamento (248%).
  - Na campanha, quem já tinha desligado não voltou com push e e-mail, então é preciso testar outro canal e outra oferta.
  - O diagnóstico mostra que a causa que vai continuar é a chegada de mais anuais ao aniversário, com pico em janeiro de 2027.
- **Resultado esperado:** com as três ondas escaladas, R$ 15,6 mil por ciclo (19,5% do CRM) e churn de 6,6% para 5,6%. Se os pilotos falharem, a perda é de R$ 5,6 mil.
- **Evidência:** [`Diagnostico_Causas_Churn.md`](Diagnostico_Causas_Churn.md); [`ROI_Plano_Retencao.md`](ROI_Plano_Retencao.md), plano em ondas; `Vitaliza_ROI.xlsx`, aba Plano em ondas.
- **Quem:** grupo, a partir da avaliação de negócio de 17/12.

## 10. Coerência do deck e cliente real no app

- **Problema:** os slides 2 e 5 diziam "não contatar" quem desligou a renovação, enquanto o anexo A6 contata parte desse grupo com oferta de religação; o mesmo grupo aparecia com 28,6%, 32,3%, 96% e 99% sem explicação. A tela do app era de uma pessoa sintética, e o guia pede a mensagem de um dos três clientes reais.
- **Escolha:**
  - "Sem contato na onda 1; pilotos de religação no A6" nos slides 2 e 5, com uma nota que concilia as quatro taxas.
  - A capa separa o efeito medido (5,9%) do que depende de piloto (5,6%); o slide 1 fala em "explicações prováveis", como o limite do A5.
  - Slide 5 com sinal, gatilho e prazo por segmento; slide 2 com valor × risco e hipótese de causa por segmento.
  - Mensagem do cliente u_5e8497a6 escrita com o prompt do app, no Claude Code, sem API, e tela do app rodando numa cópia local com esse cliente. A amostra pública continua sintética.
- **Por quê:** o guia pede coerência de ponta a ponta, incerteza tratada e a mensagem de um dos três clientes.
- **O que não mudou:** custo, ROI, público por canal e a amostra pública do app.
- **Evidência:** `saidas/apresentacao/app_tela_cliente_real.png`; perfil do segmento 1 contra o 2 em `score_3009.parquet` (48% contra 23% com menos de 90 dias, 41% contra 30% no Google Play, 70% contra 46% de treinos ao ar livre).
- **Quem:** grupo, a partir da revisão de Negócios de 17/12.
