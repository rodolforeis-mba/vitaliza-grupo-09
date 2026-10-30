# Vitaliza: dicionário de dados

Versão em Markdown de `docs/Vitaliza - Dicionário de dados.pdf` (MBA Inteli · Business Case · Módulo 2), para consulta pelo agente. Quadros de colunas, valores de categoria e contagens estão transcritos como no PDF; os textos descritivos estão resumidos em alguns trechos. Em caso de dúvida, o PDF é a referência.

## 01 Sobre este documento

Este documento descreve os arquivos do data room da Vitaliza: de onde vem cada um, o que cada linha representa e o que significa cada coluna. O contexto do negócio e os objetivos do case estão em `docs/Vitaliza - Enunciado do case.pdf`.

O time de dados da Vitaliza exportou os arquivos em 01/10/2026, com dados até a data de corte, 30/09/2026. Cada arquivo sai do sistema que o produz (o app, as lojas, o meio de pagamento do site, o BI, a rede social, o suporte e o CRM) e chega como esse sistema grava. Formatos de data, fusos horários, maiúsculas e nomes de categoria podem variar entre arquivos. Ninguém limpou os dados antes da entrega: conferir a qualidade de cada arquivo faz parte do trabalho.

Os arquivos estão organizados nas três formas de dado do módulo:

- **Tabelas** já chegam em linhas e colunas, uma linha por coisa (conta, assinatura, relação), e podem ir direto para a análise.
- **Logs de eventos** registram acontecimentos com data e hora, uma linha por acontecimento, e precisam ser contados ou medidos para virar tabela.
- **Texto e imagem** são conteúdo livre e precisam ser transformados em variável antes de entrar num modelo.

Nos quadros, os nomes de coluna e os valores aparecem exatamente como estão no arquivo. O `user_id` identifica a conta e liga todos os arquivos.

### Visão geral

| Forma | Arquivo | Uma linha por | Linhas | Seção |
| --- | --- | --- | ---: | --- |
| Tabela | `usuarios.csv` | conta | 64.948 | 02 |
| Tabela | `assinaturas.csv` | assinatura | 32.643 | 03 |
| Tabela | `amizades.csv` | relação de seguir | 113.480 | 04 |
| Tabela | `campanha_ago26.csv` | assinante sorteado | 14.120 | 05 |
| Log de eventos | `eventos_assinatura.csv` | evento | 275.565 | 06 |
| Log de eventos | `pagamentos.csv` | cobrança | 165.548 | 07 |
| Log de eventos | `uso_mensal.csv` | usuário e mês | 591.662 | 08 |
| Log de eventos | `atividades.parquet` | treino | 1.254.475 | 09 |
| Texto e imagem | `onboarding.csv` | conta | 63.929 | 10 |
| Texto e imagem | `pesquisa_saida.csv` | resposta | 643 | 11 |
| Texto e imagem | `feed_posts.csv` | post | 119.309 | 12 |
| Texto e imagem | `tickets_suporte.csv` | chamado | 4.422 | 13 |
| Texto e imagem | `heatmaps_90d/` | imagem | 12.426 + 13.047 | 14 |

## 02 Cadastro de contas

`usuarios.csv` · Tabela · uma linha por conta · 64.948 linhas

Toda pessoa que baixa o app e cria uma conta ganha uma linha, pague ou não. São todas as contas desde o lançamento, em setembro de 2020; a maior parte usa só a versão grátis. Na criação da conta, a pessoa informa e-mail, data de nascimento, sexo, cidade, estado e CEP. O app completa com o sistema do celular, a última versão do app vista e o relógio conectado, quando há um; o marketing atribui o canal de chegada.

Os campos informados pela pessoa são digitados por ela e não passam por validação. É o arquivo que liga todos os outros.

| Coluna | Descrição |
| --- | --- |
| `user_id` | identificador da conta |
| `email` | e-mail de cadastro |
| `data_cadastro` | data e hora do cadastro |
| `data_nascimento` | informada pelo usuário |
| `sexo` | informado pelo usuário |
| `cidade`, `uf` | informados pelo usuário, texto livre |
| `cep_prefixo` | 3 primeiros dígitos do CEP |
| `canal_aquisicao` | canal atribuído pelo marketing no cadastro |
| `sistema` | sistema do celular |
| `versao_app` | última versão do app vista |
| `relogio_conectado` | relógio conectado à conta, se houver |

## 03 Assinaturas

`assinaturas.csv` · Tabela · uma linha por assinatura · 32.643 linhas · retrato de 01/10/2026

Cada vez que uma conta passa a pagar, nasce uma assinatura. A mesma pessoa pode ter mais de uma ao longo do tempo. O arquivo traz as 32.643 assinaturas criadas desde 2020, com plano, canal de cobrança, data da primeira cobrança e, para as que terminaram, quando e por quê.

O sistema guarda só a situação atual de cada assinatura: a cada mudança, o campo é sobrescrito. Este arquivo é um retrato de 01/10/2026, não um histórico. Para reconstruir a situação de um assinante numa data do passado, a fonte é `eventos_assinatura.csv` (seção 06).

| Coluna | Descrição |
| --- | --- |
| `assinatura_id` | identificador |
| `user_id` | conta |
| `plano_atual` | `mensal` ou `anual` |
| `canal_cobranca` | `app_store`, `google_play`, `web_cartao` ou `web_pix` |
| `inicio` | data da primeira cobrança |
| `status_atual` | situação em 01/10/2026 |
| `renovacao_automatica` | situação em 01/10/2026 |
| `data_fim` | quando a assinatura terminou, se terminou |
| `motivo_fim` | motivo registrado no fim, se houver |

## 04 Rede de seguidores

`amizades.csv` · Tabela · uma relação de seguir por linha · 113.480 linhas

A rede funciona por seguidores. Seguir é uma decisão de mão única: se Ana segue Bruno e Bruno segue Ana, são duas linhas. Quem segue alguém passa a ver os treinos e posts dessa pessoa no feed. O arquivo guarda todas as relações de seguir, com a data de início.

Seguir e treinar junto são coisas diferentes: a companhia num treino específico fica em `atividades.parquet` (seção 09).

| Coluna | Descrição |
| --- | --- |
| `seguidor_id` | quem segue |
| `seguido_id` | quem é seguido |
| `desde` | data em que passou a seguir |

## 05 Campanha de agosto de 2026

`campanha_ago26.csv` · Tabela · uma linha por assinante · 14.120 linhas

Em 10/08/2026, o CRM fez a primeira campanha de retenção para toda a base pagante. Os 14.120 assinantes pagantes daquele dia foram sorteados em quatro grupos de tamanho parecido. Três receberam, por push e e-mail, mensagens diferentes: desafio ("Novo desafio de 6 semanas montado para você"), cupom ("Oferta para voltar a treinar") e conteúdo ("Seu plano de treino personalizado está pronto"). O grupo de controle foi sorteado para não receber nada.

É o único experimento controlado da base. Como os grupos foram sorteados, a diferença de saída entre um grupo que recebeu mensagem e o controle pode ser atribuída à mensagem. A empresa nunca analisou o resultado. Abertura e clique medem atenção; se a pessoa continuou assinante, só os eventos de assinatura dizem.

| Coluna | Descrição |
| --- | --- |
| `user_id` | conta |
| `grupo` | `controle` (sorteado para não receber), `desafio`, `cupom` ou `conteudo` |
| `enviado_em` | envio |
| `canal` | `push+email` |
| `titulo_mensagem` | título da mensagem enviada |
| `oferta` | oferta do grupo cupom: `30pct_3_meses` (mensal) ou `1_mes_gratis` (anual) |
| `abriu_push`, `abriu_email`, `clicou` | engajamento com a mensagem |

## 06 Eventos de assinatura

`eventos_assinatura.csv` · Log de eventos · um evento por linha · 275.565 linhas

Histórico da vida de cada assinatura, um acontecimento por linha: início e fim do teste, início da assinatura, cada renovação, desligamento e religamento da renovação automática, período de carência após cobrança recusada, expiração, cancelamento pelo site, reembolso e chargeback. Para quem paga pela loja, os eventos chegam por notificações do servidor da loja; para quem paga pelo site, o sistema da Vitaliza registra.

É a fonte para saber como cada assinante estava em qualquer data desde 01/07/2024, e onde aparece o cancelamento de quem paga pela loja. O horário de cada linha segue o sistema de origem.

| Coluna | Descrição |
| --- | --- |
| `user_id` | conta |
| `data_hora` | quando o evento foi recebido. As lojas mandam em UTC (terminado em "Z"); o site grava em horário de Brasília |
| `evento` | `trial_iniciado`, `trial_expirado`, `assinatura_iniciada`, `renovacao`, `renovacao_automatica_desligada`, `renovacao_automatica_religada`, `periodo_carencia`, `assinatura_expirada`, `cancelamento_web`, `reembolso`, `chargeback` |
| `plano` | plano no momento do evento |
| `canal_cobranca` | canal de cobrança |
| `detalhe` | informação adicional (nem sempre preenchida) |

O histórico de eventos começa em 01/07/2024. Assinaturas mais antigas aparecem em `assinaturas.csv` com início anterior.

## 07 Pagamentos

`pagamentos.csv` · Log de eventos · uma cobrança por linha · 165.548 linhas

Cada tentativa de cobrança vira uma linha. Pela loja, a cobrança é feita pela Apple ou pelo Google; pelo site, a Vitaliza cobra no cartão ou no Pix Automático. Quando uma cobrança é recusada, o sistema tenta de novo nos dias seguintes; cada tentativa é uma linha, com o número da tentativa. Chargeback é a contestação da cobrança junto ao banco.

Mostra quanto cada assinante pagou, quando e por qual meio, incluindo a mudança de preço do mensal em 01/03/2026 e os valores com cupom. Junto com os eventos, permite distinguir quem saiu por decisão de quem saiu por falha de cobrança.

| Coluna | Descrição |
| --- | --- |
| `pagamento_id` | identificador |
| `user_id` | conta |
| `data_hora` | quando a cobrança foi processada |
| `valor` | valor cobrado em R$ |
| `metodo` | `app_store`, `google_play`, `cartao` ou `pix_automatico` |
| `status` | `aprovado`, `recusado`, `estornado` ou `chargeback` |
| `tentativa` | número da tentativa de cobrança |

## 08 Uso mensal

`uso_mensal.csv` · Log de eventos · uma linha por usuário e mês · 591.662 linhas

Tabela dos painéis de engajamento. Todo mês, o BI consolida, por usuário, treinos registrados, tipo, minutos, dias com treino e aberturas do app. Cobre de janeiro de 2025 a setembro de 2026. É a forma mais rápida e mais resumida: o mês esconde o que aconteceu dentro dele. Para o detalhe de cada treino em 2026, a fonte é `atividades.parquet`.

| Coluna | Descrição |
| --- | --- |
| `user_id` | conta |
| `mes` | AAAA-MM |
| `atividades` | treinos registrados no mês |
| `atividades_ar_livre` | corrida, caminhada e pedal |
| `atividades_video` | treinos guiados em vídeo |
| `minutos` | minutos de treino |
| `dias_ativos` | dias com pelo menos um treino |
| `sessoes_app` | aberturas do app no mês |

## 09 Treinos

`atividades.parquet` · Log de eventos · um treino por linha · 1.254.475 linhas · 01/01 a 30/09/2026

Cada treino registrado em 2026, com início, tipo, duração e, com GPS, distância e ritmo. Chega por três caminhos: registrado no app (GPS do celular ou vídeos guiados) ou sincronizado de Garmin ou Apple Health. Com relógio, vem a frequência cardíaca média. A pessoa pode marcar outra conta como companhia. Formato parquet: ler com pandas, polars ou DuckDB.

| Coluna | Descrição |
| --- | --- |
| `atividade_id` | identificador |
| `user_id` | conta |
| `inicio` | data e hora de início, como veio da origem |
| `tipo` | tipo de treino |
| `duracao_min` | duração em minutos |
| `distancia_km` | distância, quando há GPS |
| `ritmo_min_km` | minutos por km, quando há GPS |
| `fc_media` | frequência cardíaca média, quando há relógio |
| `origem` | `app`, `garmin` ou `apple_health` |
| `gps_ok` | se o GPS registrou o percurso |
| `treino_com` | conta marcada como companhia de treino, se houver |

## 10 Questionário de entrada

`onboarding.csv` · Texto · uma linha por conta · 63.929 linhas

Ao criar a conta, a pessoa responde: objetivo com a Vitaliza, como conheceu o app, nível e quantos dias por semana pretende treinar. Objetivo e como conheceu são respostas livres; o objetivo é opcional. Para entrar num modelo, a resposta livre precisa virar variável.

| Coluna | Descrição |
| --- | --- |
| `onboarding_id` | identificador da resposta |
| `user_id` | conta |
| `respondido_em` | data da resposta |
| `objetivo_texto` | resposta livre a "Qual o seu objetivo com a Vitaliza?" (opcional) |
| `como_conheceu` | resposta livre (opcional) |
| `nivel` | nível autodeclarado |
| `dias_por_semana` | quantos dias por semana pretende treinar (texto livre) |

## 11 Pesquisa de saída

`pesquisa_saida.csv` · Texto · uma resposta por linha · 643 linhas · desde 01/06/2026

Desde 01/06/2026, quem cancela pelo site vê uma pesquisa opcional: escolhe um motivo principal e pode deixar um comentário. Quem paga pela loja nunca vê a pesquisa. É a única fonte de motivo declarado e cobre uma parte pequena das saídas.

| Coluna | Descrição |
| --- | --- |
| `resposta_id` | identificador |
| `user_id` | conta |
| `respondido_em` | data |
| `motivo_principal` | `preco`, `nao_uso`, `problema_tecnico`, `outro_app`, `saude` ou `outro` |
| `comentario` | texto livre (opcional) |

Os 3.389 fins de assinatura de junho a setembro de 2026 e as 3.362 perdas da série mensal medem coisas diferentes: a série conta só quem estava ativo no início do mês e deixa de fora assinaturas que começaram e terminaram no mesmo mês. As 643 respostas, de 641 contas, incluem 289 de quem cancelou pelo site e seguia ativo em 30/09/2026, porque o período pago terminava depois do corte.

## 12 Posts da rede social

`feed_posts.csv` · Texto · um post por linha · 119.309 linhas · desde 01/07/2025

Posts publicados de 01/07/2025 a 30/09/2026, com texto e curtidas. Textos curtos, quase sempre logo depois de um treino. Precisam virar variável antes de entrar num modelo e só podem ser usados até a data de corte da análise.

| Coluna | Descrição |
| --- | --- |
| `post_id` | identificador |
| `user_id` | autor |
| `data_hora` | publicação |
| `texto` | texto do post |
| `curtidas` | curtidas recebidas |

## 13 Chamados ao suporte

`tickets_suporte.csv` · Texto · um chamado por linha · 4.422 linhas · desde 01/07/2025

Cada chamado aberto por chat, e-mail ou pela página do app na loja, desde 01/07/2025: a primeira mensagem do cliente, a categoria escolhida pelo atendente, a situação e a data de resolução. Há duas versões do mesmo chamado: a categoria (classificação do atendente) e o texto (o problema nas palavras do cliente).

| Coluna | Descrição |
| --- | --- |
| `ticket_id` | identificador |
| `user_id` | conta |
| `aberto_em` | abertura |
| `canal` | `chat`, `email` ou `loja` |
| `texto_cliente` | primeira mensagem do cliente |
| `categoria_atendente` | categoria escolhida pelo atendente |
| `status` | `resolvido`, `aberto` ou `sem_resposta` |
| `resolvido_em` | data de resolução |

## 14 Mapas de calor das rotas

`heatmaps_90d/` · Imagem · uma imagem por assinante e data · 12.426 em 31/07 e 13.047 em 30/09/2026

O perfil de cada pessoa mostra um mapa de calor das rotas dos treinos ao ar livre: quanto mais vezes passou por um trecho, mais forte a cor. O data room traz a imagem em duas datas, nas pastas `2026-07-31/` e `2026-09-30/`. Cada arquivo `<user_id>.png` é o mapa da pessoa nos 90 dias até a data da pasta. Para virar variável, a imagem precisa ser lida, contando pixels por cor ou com um modelo que interpreta imagem.

- Só existe imagem para quem era assinante pagante naquela data e treinou ao ar livre no período.
- O mapa de fundo é estilizado e não corresponde a ruas reais.
- Cores do mapa de fundo: verde é parque, azul é água, a faixa cor de areia é praia e amarelo é avenida.
