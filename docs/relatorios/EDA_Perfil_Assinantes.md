# EDA — perfil dos assinantes

## Objetivo e população
Descrever a coorte pagante de 01/09/2026 antes de qualquer segmentação. A referência de 14.319 assinantes vem da etapa 3.1 já validada. A janela comportamental é julho e agosto. Não se usa churn, rótulo de cluster ou resultado de setembro na escolha de atributos. Plano e canal históricos são obtidos dos eventos anteriores a 01/09; o início/fim estável da assinatura delimita a coorte, conforme validação anterior. Cadastro e relógio conectado são retratos exportados em 01/10: não há histórico para confirmar seu valor em 01/09. São descritores exploratórios, não atributos históricos validados para modelagem.

## Leituras e critérios
| Bloco | Indicadores | Denominador |
|---|---|---|
| Demografia | idade, sexo, UF e região | todos os assinantes, incluindo ausências |
| Comercial | plano, canal de cobrança, aquisição, tempo de assinatura | todos |
| Onboarding | nível, dias pretendidos, temas do objetivo | todos; temas multirresposta |
| Comportamento | frequência, duração, modalidades, dias ativos, sessões | todos ou observações válidas, explicitados |
| Tecnologia | sistema, relógio cadastrado e sincronização observada | todos |
| Estatística | quantis, zeros, ausências, assimetria, Spearman e n de pares | pares válidos |

Os cruzamentos usam percentuais dentro de cada categoria. Objetivos são classificados por palavras-chave em categorias não exclusivas; revisar cobertura, ambiguidades e falsos positivos antes de interpretar. Não publicar textos originais, identificadores ou cruzamentos que exponham pessoas. O BI mede uso da conta, inclusive potencial uso grátis antes de assinar; não assumir que uma linha ausente equivale a zero. A comparação de tendência exige dois meses completos como assinante e valores observados. Fração outdoor fica ausente sem treino, distinguindo falta de atividade de preferência indoor.

## Variáveis candidatas (hipóteses, não seleção definitiva)
- Frequência: testar treinos válidos como medida principal, confrontando dias ativos, sessões e BI; evitar multiplicar peso de frequência.
- Duração: minutos por treino ou total, conforme associação com frequência; examinar assimetria e extremos.
- Tempo de assinatura: manter como dimensão candidata, testar transformação se necessário.
- Tendência: apenas janelas comparáveis; avaliar estratégia explícita para novos assinantes.
- Preferência de modalidade: fração outdoor entre quem treinou e estado sem treino separado; avaliar codificação na próxima etapa.
- Relógio: descrever fontes e medir diferenças; não inferir preferência pelo dispositivo a partir da divergência de contagens.
- Perfil comercial, demográfico e objetivos: inicialmente descritores; inclusão no modelo só com justificativa e revisão.

A regra de redundância |Spearman| ≥ 0,85 é uma sinalização exploratória, não exclusão automática. Conferir n de pares, distribuição e sentido de negócio. Não aplicar transformação nem escolher K nesta etapa.

## Resultados
Aguardam execução com dados originais. O script gera tabelas, gráficos e uma leitura automática inicial em `saidas/eda/perfil_assinantes/resultados.md`. Revisar essa leitura e complementar com interpretações humanas antes de aprovar. Não há novos números reais neste documento.
