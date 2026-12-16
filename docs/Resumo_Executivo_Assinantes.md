# Vitaliza | Quem são os assinantes?

**Resumo executivo · Grupo 8 · corte de dados: 30/09/2026**  
**Coorte analisada para segmentação:** 14.319 assinantes pagantes em 01/09/2026.  
**Fontes agregadas:** [perfil geral](../saidas/eda/perfil_assinantes/perfil.csv), [perfil dos grupos](../saidas/segmentacao/perfil_grupos.csv), [descritores](../saidas/segmentacao/descritores_grupos.csv) e [saída por momento da renovação](../saidas/personas/saida_por_momento.csv).

## A base antes dos grupos

A coorte tem forte presença de assinantes entre 35 e 54 anos, concentração no Sudeste e predominância do plano anual (58,4%). Saúde (18,0%) e performance (14,7%) são os objetivos mais citados no onboarding; cerca de 30% das respostas não têm conteúdo útil. Idade, sexo, região e canal de aquisição descrevem a base, mas pouco diferenciam a frequência de treino.

A fonte correta para medir atividade é o registro detalhado de treinos, que inclui Garmin e Apple Watch. O painel do BI subconta a atividade de quem sincroniza relógios.

## Cinco perfis de uso

| Perfil | Assinantes | Treinos em jul–ago (mediana) | Ao ar livre (mediana) | Tempo de assinatura (mediana) | Leitura principal |
|---|---:|---:|---:|---:|---|
| Frequentes ao ar livre | 4.121 (28,8%) | 25 | 81% | 305 dias | Uso frequente e preferência outdoor; performance é o objetivo mais citado. |
| Treino em ambiente fechado | 4.701 (32,8%) | 18 | 14% | 307 dias | Atividade regular majoritariamente indoor; saúde e mente aparecem com mais força. |
| Esporádicos ao ar livre | 2.623 (18,3%) | 6 | 88% | 328 dias | Baixa frequência, mas forte preferência outdoor; performance é recorrente. |
| Novos | 1.747 (12,2%) | 10 | 71% | 24 dias | Histórico curto; maior presença de aquisição por influenciador e objetivo estético. |
| Sem treino | 1.127 (7,9%) | 0 | — | 380 dias | Sem treino válido na janela observada; quase todos no anual. |

## Como os grupos foram construídos

O K-Means foi aplicado a 13.192 pessoas que treinaram em julho e agosto, com três medidas: raiz quadrada do número de treinos válidos, parcela de treinos ao ar livre e logaritmo do tempo de assinatura, todas padronizadas. As 1.127 pessoas sem treino válido ficaram em grupo separado porque não existe parcela ao ar livre a calcular.

Foi escolhido K=4 entre quem treinou. A silhueta de 0,337 é modesta: os perfis ajudam a organizar decisões, mas não representam tipos naturais com fronteiras rígidas. A escolha também considerou estabilidade e utilidade para o negócio. A revisão formal da Gabriela está no PR #4.

## O que isso sugere para produto, conteúdo e comunicação

- **Frequentes ao ar livre:** aprofundar recursos de rota e evolução; conteúdo de progressão para corrida e pedal; comunicação de baixa frequência e orientada a novidades relevantes.
- **Treino em ambiente fechado:** melhorar descoberta e continuidade de experiências indoor; conteúdo de saúde e bem-estar; resumos de progresso com comunicação configurável.
- **Esporádicos ao ar livre:** testar desafios opt-in e metas graduais; conteúdo curto de corrida e pedal; mensagens contextuais sobre progresso, sem excesso de disparos.
- **Novos:** reduzir fricção do primeiro acesso; conteúdo progressivo para iniciantes; jornada de boas-vindas nos primeiros 30 dias.
- **Sem treino:** pesquisar barreiras antes de recomendar uma solução; oferecer trilhas de retomada de baixa barreira; comunicação empática e opt-in.

Essas recomendações são hipóteses derivadas dos perfis observados, não efeitos comprovados. Precisam ser testadas com grupos de controle.

## Leitura adicional de retenção

Não se deve misturar os riscos dos contratos. Na coorte de setembro, a saída mensal foi 6,4% entre assinantes mensais. Entre anuais no mês de aniversário, 45,5% não renovaram. Entre anuais fora do aniversário, houve 8 saídas em 7.652 (0,1%). Esses resultados são observacionais e não demonstram que o perfil cause a saída.

## Limites

- Os perfis usam julho e agosto; podem mudar ao longo do tempo.
- Cadastro e relógio conectado são retratos de 01/10, não históricos.
- A silhueta indica separação limitada entre grupos.
- A coorte de 01/09 não inclui novos assinantes de setembro. Para a população ativa em 30/09, esses novos recebem a categoria explícita “Novo em setembro · sem janela comparável”, pois não há observação prévia de julho/agosto. A contagem final precisa ser reexecutada com o data room original.
