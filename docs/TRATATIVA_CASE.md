# Tratativa do case Vitaliza do grupo 8

> **Documento histórico:** plano de trabalho do início do case. A entrega final está no [README](../README.md#entrega-final-20122026).

Este arquivo orienta a continuidade do trabalho do MBA IA for Business do Inteli: estudar a saída de assinantes da Vitaliza, investigar fatores associados e propor ações de retenção apoiadas em evidências. É o plano do grupo e não substitui o enunciado, o dicionário de dados ou as premissas oficiais, ainda pendentes.

## Identificação e continuidade

- Projeto: Vitaliza, grupo 8.
- Repositório público: https://github.com/rodolforeis-mba/vitaliza-grupo-09. Por ser público, ele não guarda dados de assinantes: o app usa uma amostra sintética.
- Branch de trabalho publicada: main.
- Regras obrigatórias: [AGENTS.md](../AGENTS.md).
- Inventário técnico: [saidas/inventario.md](../saidas/inventario.md).
- Revisão da configuração: [saidas/revisao_roteiro.md](../saidas/revisao_roteiro.md).
- Registro de decisões: [decisoes.md](../decisoes.md).

O vínculo do projeto com esse repositório deve ser preservado. Não criar outro repositório para continuar este case. Antes de editar, consultar a versão atual da main e verificar alterações locais. Ao terminar uma entrega autorizada, revisar o conteúdo e publicar um commit descritivo. Pela integração GitHub, usar o SHA atual da branch como guarda contra sobrescrita; pelo terminal autenticado, atualizar antes de trabalhar e enviar ao concluir. Se houver alterações de colegas, reconciliar antes de publicar, sem envio forçado.

A integração e o navegador foram autenticados nesta sessão. O Git do terminal não possui credencial própria validada; o login na integração não autentica automaticamente git pull/push. Uma eventual expiração de acesso exige reconexão segura. Não registrar tokens neste documento ou no Git.

## Dados organizados e preservados

Os 14 arquivos do novo envio foram organizados na pasta persistente `Vitaliza Grupo 8/Dados originais`, com os nomes de origem. Neste ambiente de trabalho, os dados tabulares estão em `dados/brutos/` e os heatmaps em `dados/brutos/heatmaps_90d/<data>/`.

O conteúdo dos 12 arquivos tabulares e dos dois ZIPs de heatmaps foi comparado por SHA-256 com o pacote original recebido. Todos são idênticos. Não foram substituídos, modificados nem duplicados os arquivos brutos já organizados.

`pagamentos(1).csv` tem o mesmo conteúdo de `dados/brutos/pagamentos.csv`. O sufixo do upload não representa uma nova base. Usar apenas a cópia canônica `pagamentos.csv` nas análises, evitando dupla contagem. O arquivo enviado com o nome original permanece preservado.

| Arquivo de trabalho | Registros inventariados |
| --- | ---: |
| amizades.csv | 113.480 |
| assinaturas.csv | 32.643 |
| atividades.parquet | 1.254.475 |
| campanha_ago26.csv | 14.120 |
| eventos_assinatura.csv | 275.565 |
| feed_posts.csv | 119.309 |
| onboarding.csv | 63.929 |
| pagamentos.csv | 165.548 |
| pesquisa_saida.csv | 643 |
| tickets_suporte.csv | 4.422 |
| uso_mensal.csv | 591.662 |
| usuarios.csv | 64.948 |

| Pacote de heatmaps | Destino de trabalho | Imagens |
| --- | --- | ---: |
| heatmaps_2026-07-31.zip | dados/brutos/heatmaps_90d/2026-07-31/ | 12.426 |
| heatmaps_2026-09-30.zip | dados/brutos/heatmaps_90d/2026-09-30/ | 13.047 |

Os dados brutos e o ambiente virtual ficam fora do GitHub, conforme o roteiro. O acesso ao repositório não concede automaticamente acesso aos arquivos de dados. O compartilhamento das bases com o grupo deve ser realizado separadamente e sob autorização do responsável.

## Regras de tratamento

1. Não alterar, mover ou apagar os originais de `dados/brutos/`. Trabalhar com cópias e tabelas derivadas em `dados/processados/`.
2. Usar o corte de 30/09/2026 para análises de negócio; registrar limites de data, fuso e critérios de inclusão de cada base. O inventário estrutural descreve os arquivos completos, sem filtro temporal.
3. `assinaturas.csv` é um retrato de 01/10/2026. Reconstruir estados históricos com `eventos_assinatura.csv`, sem atribuir o status atual a datas anteriores.
4. As lojas usam horários UTC terminados em Z e o site usa horário de Brasília, conforme o roteiro. Confirmar o significado de cada campo antes de converter; preservar o valor original e criar campos derivados. Não usar horário UTC diretamente para separar meses de Brasília.
5. Validar chaves, duplicidades e cardinalidade antes de cada junção. Não assumir que user_id é único em todos os arquivos. Registrar linhas antes/depois e explicar qualquer multiplicação de registros.
6. Registrar vazios, tipos, valores inválidos e exclusões. Identificadores e códigos, como CEP, não devem perder zeros à esquerda em tabelas derivadas. Não converter textos monetários ou datas por suposição sem conferir formato, significado e dicionário.
7. Para cálculos financeiros, confirmar moeda, separador decimal, status, estornos, tentativas e regra de competência. Usar precisão decimal ou centavos inteiros e explicitar o momento do arredondamento. Não confundir soma de tentativas com receita nem afirmar valor líquido sem definição oficial.
8. Documentar toda limpeza em `decisoes.md`, com motivo, critério e número de linhas afetadas. Não preencher ausências nem eliminar duplicidades automaticamente.
9. Ler somente as fontes necessárias à pergunta da vez. Ler parquet com pandas e pyarrow; para os heatmaps, o inventário exige somente quantidade e exemplo por data.
10. Não publicar registros individuais, e-mails, textos de clientes ou dados identificáveis nos resultados do GitHub. Usar agregações pertinentes ao case e revisar cada entrega antes do commit.

## Plano de análise

As etapas abaixo são propostas de trabalho; não representam conclusões já obtidas. Cada tarefa com mais de um passo exige plano e aprovação, conforme AGENTS.md.

| Etapa | Trabalho | Critério para concluir |
| --- | --- | --- |
| 1. Confirmar o case | Receber enunciado, dicionário e premissas; confirmar perguntas, período e lista de arquivos. | Escopo e definições oficiais registrados, sem inventar coluna ou significado. |
| 2. Validar as bases | Comparar o inventário com o dicionário; conferir formatos, chaves, duplicidades e relações somente das fontes necessárias. | Divergências explicadas e decisões de limpeza documentadas. |
| 3. Definir indicadores | Acordar conceito de saída, unidade de análise, base elegível, denominadores, janelas e receita. | Fórmulas reproduzíveis e validadas com o enunciado; distinguir usuário e assinatura. |
| 4. Reconstruir a situação histórica | Usar os eventos de assinatura até o corte, com regras de ordenação e tratamento de eventos concorrentes documentadas. | Estados e transições consistentes, contagens intermediárias e casos ambíguos destacados. |
| 5. Investigar fatores associados | Explorar coortes, uso, onboarding, suporte, pagamentos e contexto social conforme a hipótese. | Comparações com tamanho de amostra, elegibilidade e limitações; associação não apresentada como causa. |
| 6. Avaliar a campanha | Confirmar como os grupos da campanha foram formados, exposição e janela de resultado. | Comparação compatível com o desenho real; sem alegar efeito causal apenas por diferença entre grupos. |
| 7. Priorizar ações | Traduzir evidências em ações de retenção, público elegível, responsável e métrica de acompanhamento. | Justificativas verificáveis; custos, retorno e metas claramente identificados como estimativas quando aplicável. |
| 8. Entregar e compartilhar | Salvar código e resultados agregados; atualizar decisões, limitações e próximos passos. | Trabalho reproduzível, sem dados brutos ou credenciais no Git; commit confirmado na main. |

## Hipóteses para investigação

| Hipótese a testar | Fontes candidatas, conforme dicionário | Verificação necessária |
| --- | --- | --- |
| Menor engajamento antecede a saída | uso_mensal, atividades, eventos_assinatura | Medir comportamento anterior ao evento, evitando informação futura. |
| Problemas de cobrança se associam à saída | pagamentos, eventos_assinatura | Diferenciar falha, nova tentativa, pagamento e encerramento; validar a ordem temporal. |
| Expectativas no onboarding diferem entre perfis | onboarding, usuarios, eventos_assinatura | Conferir seleção dos respondentes e tratamento das ausências. |
| Experiências de suporte se associam à retenção | tickets_suporte, eventos_assinatura | Comparar períodos equivalentes e considerar que clientes com problemas buscam mais suporte. |
| Relações sociais ou campanha se associam à retenção | amizades, feed_posts, campanha_ago26 | Confirmar cronologia, elegibilidade, grupos e variáveis de confusão. |
| Pesquisa de saída indica motivos recorrentes | pesquisa_saida | Avaliar vieses de resposta; não generalizar a todos os assinantes sem evidência. |

## Pendências e próximo passo

- [x] Estrutura, ambiente, regras e inventário técnico criados.
- [x] Repositório publicado (público) e vinculado a este projeto.
- [x] Novo envio conferido: 11 CSVs, 1 parquet e 2 ZIPs, idênticos aos originais já organizados.
- [x] Arquivos enviados organizados em pasta persistente do projeto, sem modificar seu conteúdo.
- [x] Receber enunciado, dicionário e premissas oficiais (PDFs em `docs/`; premissas na seção 03 do enunciado; versão Markdown em `docs/dicionario_dados.md`).
- [x] Esclarecer os 11 CSVs recebidos frente aos 12 previstos no roteiro: o dicionário lista 11 CSVs; a divergência é do roteiro (ver `decisoes.md`, 29/10/2026).
- [x] Validar colunas e formatos contra o dicionário (ver `saidas/inventario.md` e `decisoes.md`).
- [x] Validar chaves e relações entre os arquivos antes das junções: 21 verificações ok em 28/11/2026 (`saidas/validacao/validacao_chaves.csv`).
- [x] Confirmar definições de churn, base elegível e receita: regras em `decisoes.md` (28/11/2026). Recalculadas dos brutos, conferem com o enunciado e o dicionário em 37 de 38 valores, e o único restante é uma ressalva explicada (`saidas/validacao/validacao.md`). A receita líquida de setembro foi recalculada: R$ 436.442,35.
- [ ] Validar a configuração de cada integrante no próprio computador e o acesso separado ao data room. Gabriel (Windows, Python 3.15): validado em 28/11/2026, sem JupyterLab (ver `decisoes.md`).

Situação em 28/11/2026: documentação oficial incorporada; etapas 1 a 3 (coorte, K-Means K=5, perfis), EDA e mini deck concluídos; números de base, churn e receita recalculados e validados (`saidas/validacao/validacao.md`). O trabalho está na branch `eda-correlacao` e ainda precisa entrar na `main`.

Próximos passos, cada um com plano a aprovar: (1) levar a branch `eda-correlacao` à `main`; (2) avaliar a campanha de 10/08 contra o controle sorteado (objetivo 3 da seção 02 do enunciado); (3) testar o K-Means com uma só medida de frequência; (4) modelo de previsão de saída em 60 dias (objetivo 4).
