# Inventário do data room Vitaliza · grupo 9

## Escopo e limitações

Inventário estrutural dos arquivos recebidos. Nenhum filtro, junção ou limpeza foi aplicado. Os números representam os arquivos completos, sem aplicação de corte temporal para análise de negócio.

O pacote recebido contém 11 CSVs; o roteiro de configuração prevê 12. Sem a lista oficial não é possível concluir se há arquivo faltante ou divergência no roteiro. Enunciado, dicionário, LEIA-ME.md e premissas.md não vieram no pacote. Comparação de colunas e tipos esperados permanece pendente.

Tipos são os detectados pelo pandas na leitura padrão, não uma validação do significado das colunas. Vazios seguem a detecção padrão de valores ausentes do pandas. Textos vazios ou espaços e sentinelas não convencionais podem exigir revisão quando o dicionário estiver disponível.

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

Pendente: docs/dicionario_dados.md não foi recebido. Não foram atribuídos significados, formatos esperados ou decisões de limpeza às colunas sem essa referência.

## Preservação

Nenhum arquivo de dados/brutos/ foi modificado pelo inventário. Dados permanecem excluídos do Git. A proteção contra escrita é aplicada e verificada na etapa de importação.
