# Inventário do data room Vitaliza · grupo 8

## Escopo e limitações

Inventário estrutural dos arquivos recebidos. Nenhum filtro, junção ou limpeza foi aplicado. Os números representam os arquivos completos, sem aplicação de corte temporal para análise de negócio.

O data room tem 11 CSVs, o atividades.parquet e a pasta heatmaps_90d/, como lista a Visão geral do dicionário (docs/dicionario_dados.md). O "12 arquivos .csv" do roteiro de configuração é uma divergência do roteiro, não arquivo faltante.

Tipos são os detectados pelo pandas na leitura padrão, não uma validação do significado das colunas. Vazios seguem a detecção padrão de valores ausentes do pandas. A seção Comparação com o dicionário lê os valores brutos como texto e aponta sentinelas e formatos que diferem do dicionário.

## amizades.csv

- Linhas: 113,480.
- Colunas: 3.
- Linhas antes/depois: 113,480 / 113,480; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| seguidor_id | str | 0 |
| seguido_id | str | 0 |
| desde | str | 0 |

## assinaturas.csv

- Linhas: 32,643.
- Colunas: 9.
- Linhas antes/depois: 32,643 / 32,643; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| assinatura_id | str | 0 |
| user_id | str | 0 |
| plano_atual | str | 0 |
| canal_cobranca | str | 0 |
| inicio | str | 0 |
| status_atual | str | 0 |
| renovacao_automatica | str | 0 |
| data_fim | str | 14,813 |
| motivo_fim | str | 14,813 |

## atividades.parquet

- Linhas: 1,254,475.
- Colunas: 11.
- Linhas antes/depois: 1,254,475 / 1,254,475; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| atividade_id | str | 0 |
| user_id | str | 0 |
| inicio | str | 0 |
| tipo | str | 0 |
| duracao_min | float64 | 0 |
| distancia_km | float64 | 574,835 |
| ritmo_min_km | float64 | 582,290 |
| fc_media | float64 | 764,987 |
| origem | str | 0 |
| gps_ok | bool | 0 |
| treino_com | str | 0 |

## campanha_ago26.csv

- Linhas: 14,120.
- Colunas: 9.
- Linhas antes/depois: 14,120 / 14,120; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| user_id | str | 0 |
| grupo | str | 0 |
| enviado_em | str | 3,579 |
| canal | str | 3,579 |
| titulo_mensagem | str | 3,579 |
| oferta | str | 10,648 |
| abriu_push | bool | 0 |
| abriu_email | bool | 0 |
| clicou | bool | 0 |

## eventos_assinatura.csv

- Linhas: 275,565.
- Colunas: 6.
- Linhas antes/depois: 275,565 / 275,565; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| user_id | str | 0 |
| data_hora | str | 0 |
| evento | str | 0 |
| plano | str | 72,873 |
| canal_cobranca | str | 0 |
| detalhe | str | 269,494 |

## feed_posts.csv

- Linhas: 119,309.
- Colunas: 5.
- Linhas antes/depois: 119,309 / 119,309; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| post_id | str | 0 |
| user_id | str | 0 |
| data_hora | str | 0 |
| texto | str | 0 |
| curtidas | int64 | 0 |

## onboarding.csv

- Linhas: 63,929.
- Colunas: 7.
- Linhas antes/depois: 63,929 / 63,929; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| onboarding_id | str | 0 |
| user_id | str | 0 |
| respondido_em | str | 0 |
| objetivo_texto | str | 5,467 |
| como_conheceu | str | 4,586 |
| nivel | str | 4,513 |
| dias_por_semana | str | 6,368 |

## pagamentos.csv

- Linhas: 165,548.
- Colunas: 7.
- Linhas antes/depois: 165,548 / 165,548; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| pagamento_id | str | 0 |
| user_id | str | 0 |
| data_hora | str | 0 |
| valor | str | 0 |
| metodo | str | 0 |
| status | str | 0 |
| tentativa | int64 | 0 |

## pesquisa_saida.csv

- Linhas: 643.
- Colunas: 5.
- Linhas antes/depois: 643 / 643; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| resposta_id | str | 0 |
| user_id | str | 0 |
| respondido_em | str | 0 |
| motivo_principal | str | 0 |
| comentario | str | 183 |

## tickets_suporte.csv

- Linhas: 4,422.
- Colunas: 8.
- Linhas antes/depois: 4,422 / 4,422; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| ticket_id | str | 0 |
| user_id | str | 0 |
| aberto_em | str | 0 |
| canal | str | 0 |
| texto_cliente | str | 0 |
| categoria_atendente | str | 0 |
| status | str | 0 |
| resolvido_em | str | 1,505 |

## uso_mensal.csv

- Linhas: 591,662.
- Colunas: 8.
- Linhas antes/depois: 591,662 / 591,662; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| user_id | str | 0 |
| mes | str | 0 |
| atividades | int64 | 0 |
| atividades_ar_livre | int64 | 0 |
| atividades_video | int64 | 0 |
| minutos | int64 | 0 |
| dias_ativos | int64 | 0 |
| sessoes_app | int64 | 0 |

## usuarios.csv

- Linhas: 64,948.
- Colunas: 12.
- Linhas antes/depois: 64,948 / 64,948; sem filtros ou junções.

| Coluna | Tipo detectado | Vazios |
| --- | --- | ---: |
| user_id | str | 0 |
| email | str | 0 |
| data_cadastro | str | 0 |
| data_nascimento | str | 3,301 |
| sexo | str | 3,142 |
| cidade | str | 0 |
| uf | str | 0 |
| cep_prefixo | float64 | 1,894 |
| canal_aquisicao | str | 0 |
| sistema | str | 0 |
| versao_app | str | 0 |
| relogio_conectado | str | 0 |

## Heatmaps

| Data | Imagens | Exemplo |
| --- | ---: | --- |
| 2026-07-31 | 12,426 | u_0001651d.png |
| 2026-09-30 | 13,047 | u_0001651d.png |

## Comparação com o dicionário

Referência: docs/dicionario_dados.md. Gerado por src/comparar_dicionario.py. Leitura de todas as colunas como texto, sem conversão de vazios; nenhum arquivo de dados/brutos/ foi alterado.

### Linhas

| Arquivo | Dicionário | Base | Situação |
| --- | ---: | ---: | --- |
| usuarios.csv | 64,948 | 64,948 | ok |
| assinaturas.csv | 32,643 | 32,643 | ok |
| amizades.csv | 113,480 | 113,480 | ok |
| campanha_ago26.csv | 14,120 | 14,120 | ok |
| eventos_assinatura.csv | 275,565 | 275,565 | ok |
| pagamentos.csv | 165,548 | 165,548 | ok |
| uso_mensal.csv | 591,662 | 591,662 | ok |
| atividades.parquet | 1,254,475 | 1,254,475 | ok |
| onboarding.csv | 63,929 | 63,929 | ok |
| pesquisa_saida.csv | 643 | 643 | ok |
| feed_posts.csv | 119,309 | 119,309 | ok |
| tickets_suporte.csv | 4,422 | 4,422 | ok |

### Colunas

| Arquivo | Faltam | Sobram |
| --- | --- | --- |
| usuarios.csv | — | — |
| assinaturas.csv | — | — |
| amizades.csv | — | — |
| campanha_ago26.csv | — | — |
| eventos_assinatura.csv | — | — |
| pagamentos.csv | — | — |
| uso_mensal.csv | — | — |
| atividades.parquet | — | — |
| onboarding.csv | — | — |
| pesquisa_saida.csv | — | — |
| feed_posts.csv | — | — |
| tickets_suporte.csv | — | — |

### Categorias listadas no dicionário

Valores fora da lista do dicionário (inclui vazios).

| Arquivo | Coluna | Linhas fora da lista | Valores fora da lista (mais comuns) |
| --- | --- | ---: | --- |
| assinaturas.csv | plano_atual | 60 | `cortesia` (60) |
| assinaturas.csv | canal_cobranca | 60 | `interno` (60) |
| campanha_ago26.csv | grupo | 0 | — |
| campanha_ago26.csv | canal | 3,579 | `` (3,579) |
| campanha_ago26.csv | oferta | 10,648 | `` (10,648) |
| eventos_assinatura.csv | evento | 0 | — |
| eventos_assinatura.csv | plano | 72,873 | `` (72,873) |
| eventos_assinatura.csv | canal_cobranca | 0 | — |
| pagamentos.csv | metodo | 0 | — |
| pagamentos.csv | status | 0 | — |
| atividades.parquet | origem | 0 | — |
| pesquisa_saida.csv | motivo_principal | 0 | — |
| tickets_suporte.csv | canal | 0 | — |
| tickets_suporte.csv | status | 0 | — |

### Categorias sem lista no dicionário

Variações = valores que viram o mesmo depois de tirar espaços e maiúsculas.

| Arquivo | Coluna | Valores distintos | Grupos com variação | Exemplos |
| --- | --- | ---: | ---: | --- |
| usuarios.csv | sexo | 7 | 0 | — |
| usuarios.csv | uf | 11 | 0 | — |
| usuarios.csv | canal_aquisicao | 7 | 0 | — |
| usuarios.csv | sistema | 5 | 2 | `android` / `Android`; `ios` / `IOS` / `iOS` |
| usuarios.csv | relogio_conectado | 3 | 0 | — |
| assinaturas.csv | status_atual | 3 | 0 | — |
| assinaturas.csv | renovacao_automatica | 2 | 0 | — |
| assinaturas.csv | motivo_fim | 5 | 0 | — |
| atividades.parquet | tipo | 11 | 0 | — |
| onboarding.csv | nivel | 4 | 0 | — |
| tickets_suporte.csv | categoria_atendente | 6 | 0 | — |

### Formatos de data

Padrão: dígitos viram 9 e letras viram a.

| Arquivo | Coluna | Padrões distintos | Padrões mais comuns |
| --- | --- | ---: | --- |
| usuarios.csv | data_cadastro | 1 | `9999-99-99 99:99:99` (64,948) |
| usuarios.csv | data_nascimento | 2 | `9999-99-99` (61,647); `(vazio)` (3,301) |
| assinaturas.csv | inicio | 1 | `9999-99-99` (32,643) |
| assinaturas.csv | data_fim | 2 | `9999-99-99` (17,830); `(vazio)` (14,813) |
| amizades.csv | desde | 1 | `9999-99-99` (113,480) |
| campanha_ago26.csv | enviado_em | 2 | `9999-99-99 99:99:99` (10,541); `(vazio)` (3,579) |
| eventos_assinatura.csv | data_hora | 2 | `9999-99-99a99:99:99a` (186,323); `9999-99-99 99:99:99` (89,242) |
| pagamentos.csv | data_hora | 2 | `9999-99-99a99:99:99a` (112,126); `9999-99-99 99:99:99` (53,422) |
| uso_mensal.csv | mes | 1 | `9999-99` (591,662) |
| atividades.parquet | inicio | 1 | `9999-99-99 99:99:99` (1,254,475) |
| onboarding.csv | respondido_em | 1 | `9999-99-99` (63,929) |
| pesquisa_saida.csv | respondido_em | 1 | `9999-99-99` (643) |
| feed_posts.csv | data_hora | 1 | `9999-99-99 99:99:99` (119,309) |
| tickets_suporte.csv | aberto_em | 1 | `9999-99-99 99:99:99` (4,422) |
| tickets_suporte.csv | resolvido_em | 2 | `9999-99-99` (2,917); `(vazio)` (1,505) |

### Heatmaps

| Data | Dicionário | Base | Situação |
| --- | ---: | ---: | --- |
| 2026-07-31 | 12,426 | 12,426 | ok |
| 2026-09-30 | 13,047 | 13,047 | ok |

### Outros pontos

- usuarios.csv · `cep_prefixo`: 1,894 vazios; 1,094 preenchidos sem 3 dígitos (padrões: `99` (1,094)).
- campanha_ago26.csv · `canal` vazio por grupo: `controle` (3,579).
- campanha_ago26.csv · `oferta` preenchida por grupo: `cupom` (3,472).
- eventos_assinatura.csv · `app_store`: 92,741 horários com "Z" e 0 sem "Z".
- eventos_assinatura.csv · `google_play`: 93,582 horários com "Z" e 0 sem "Z".
- eventos_assinatura.csv · `web_cartao`: 0 horários com "Z" e 58,775 sem "Z".
- eventos_assinatura.csv · `web_pix`: 0 horários com "Z" e 30,467 sem "Z".
- eventos_assinatura.csv · `plano` vazio por evento: `trial_iniciado` (46,996); `trial_expirado` (19,143); `renovacao_automatica_desligada` (6,734).
- pagamentos.csv · `valor`: 19,750 valores não numéricos na leitura padrão; padrões mais comuns: `99.99` (130,140); `a$ 99,99` (17,746); `999.99` (15,290); `a$ 999,99` (2,004); `-99.99` (206).
- pagamentos.csv · `valor` no formato "R$ 99,99" por método: `cartao` (13,044); `pix_automatico` (6,706).
- pagamentos.csv · `valor` negativo por status: `chargeback` (296); `estornado` (72).
- pagamentos.csv · `app_store`: 57,020 horários com "Z" e 0 sem "Z".
- pagamentos.csv · `cartao`: 0 horários com "Z" e 34,676 sem "Z".
- pagamentos.csv · `google_play`: 55,106 horários com "Z" e 0 sem "Z".
- pagamentos.csv · `pix_automatico`: 0 horários com "Z" e 18,746 sem "Z".
- uso_mensal.csv · `mes` vai de 2025-01 a 2026-09 (dicionário: 2025-01 a 2026-09).
- atividades.parquet · `treino_com`: 1,240,338 textos vazios e 14,137 preenchidos; o dicionário diz "se houver", mas a coluna não tem nulos.

## Preservação

Nenhum arquivo de dados/brutos/ foi modificado pelo inventário. Dados permanecem excluídos do Git. A proteção contra escrita é aplicada e verificada na etapa de importação.
