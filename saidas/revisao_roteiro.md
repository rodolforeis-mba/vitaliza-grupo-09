# Revisão do roteiro de configuração do grupo 8

A revisão confrontou o Word de instruções, o ZIP recebido, o projeto neste ambiente Linux e o repositório publicado (privado em outubro, público desde a entrega). A estrutura e a publicação estão verificadas. O roteiro ainda não está integralmente concluído: faltam documentação do case, esclarecimento da contagem de CSVs e configuração nos computadores dos participantes.

## Conferência das etapas

| Etapa do Word | Situação | Evidência ou pendência |
| --- | --- | --- |
| 1 e 2. Pasta e estrutura | Concluídas neste ambiente | vitaliza-grupo-09 com docs/, dados/brutos/, dados/processados/, notebooks/, src/ e saidas/. Não foi criada pasta no computador pessoal. |
| 2. Regras e arquivos iniciais | Verificados | AGENTS.md corresponde ao modelo, com grupo 8 e comandos preenchidos; CLAUDE.md contém @AGENTS.md; .gitignore corresponde às seis regras exigidas; quatro .gitkeep vazios; README e registro de decisões presentes. |
| 3. Importação | Parcial | Todos os 11 CSVs, o parquet e os dois conjuntos de heatmaps recebidos foram importados. O roteiro prevê 12 CSVs; sem lista oficial, isso não prova qual arquivo faltaria nem exclui divergência no roteiro. |
| 3. Documentação | Pendente | Não recebidos PDFs do enunciado e dicionário, LEIA-ME.md, dicionario_dados.md e premissas.md. O roteiro de tratativa do grupo está em docs/, mas não substitui a documentação oficial pendente. |
| 3. Preservação | Verificada neste ambiente | Os 12 arquivos tabulares são idênticos ao ZIP por SHA-256. Não há ZIP, .DS_Store ou __MACOSX em dados/brutos/. Arquivos 0444 e diretórios 0555. Teste sem privilégios que contornem permissões recusou escrita. |
| 4. Python | Concluída neste ambiente | .venv isolado; pandas, pyarrow 26, matplotlib e JupyterLab importados; pip check sem incompatibilidades; requisitos com versões fixadas. |
| 4. Leitura das bases | Verificada | atividades.parquet: 1.254.475 linhas; usuarios.csv: 64.948 linhas. Inventário reproduzido após a revisão. |
| 5 e 6. Autenticação | Fluxo adaptado | Conta autenticada pela integração GitHub e navegador. Não foram criados .env/token nem instalado/autenticado gh. O fluxo literal de terminal do Word não foi executado; git fetch/pull/push pelo terminal ainda requer credencial própria. Não é necessário criar token para operar pela integração disponível. |
| 6. Publicação | Verificada | Repositório (privado em outubro, hoje público) rodolforeis-mba/vitaliza-grupo-09, branch main; estrutura, regras, dependências, código e inventário publicados. O primeiro commit remoto tem a mensagem exigida. |
| 6. Exclusões | Verificadas | dados/, .venv/ e .env são ignorados e não constam da árvore remota. |
| 7. Entrada do grupo | Pendente | Convites ainda não enviados. Cada colega precisa aceitar o convite, obter os dados separadamente e configurar seu computador. |
| 8. Inventário | Parcial | Contagens, colunas, tipos detectados e vazios dos arquivos recebidos; contagem e exemplo por data dos heatmaps. Comparação com o dicionário e decisões sobre diferenças semânticas aguardam documentação. |
| 9. Compartilhamento | Publicação disponível | Alterações desta revisão publicadas na main. O fluxo de git pull e git push nos computadores dos colegas ainda precisa ser configurado e validado. |

## Ajustes feitos nesta revisão

- Marcadores de plataforma em pexpect e ptyprocess para não exigir esses pacotes de terminal POSIX no Windows. As versões do ambiente Linux permanecem fixadas; instalação Windows/macOS ainda não foi testada.
- README ampliado com os passos de entrada dos colegas e com as limitações reais da configuração atual.
- Inventário ajustado para registrar a divergência de quantidade sem afirmar, sem evidência, que um CSV está faltando.
- Histórico Git local alinhado ao histórico remoto para continuar o trabalho pela integração, preservando o histórico local anterior em uma branch de reserva. Isso não autentica o terminal.

## Resultado

O repositório pode ser compartilhado como estrutura de trabalho inicial. Não deve ser apresentado ao grupo como conclusão integral do roteiro. Para concluir o case, são necessários o enunciado, o dicionário e as premissas, o esclarecimento sobre os 11/12 CSVs e a configuração individual dos computadores.
