# Configuração do projeto Vitaliza · grupo 8

## Concluído

- Estrutura, regras e ambiente Python configurados.
- pandas 3.1.0, pyarrow 26.0.0, matplotlib 3.11.2 e JupyterLab 4.6.4 instalados; importações e pip check verificados.
- Versões completas em requirements.txt.
- Recebidos e importados 11 CSVs e atividades.parquet, sem alterar os originais.
- Heatmaps unificados em dados/brutos/heatmaps_90d/: 12.426 imagens em 2026-07-31 e 13.047 em 2026-09-30.
- Dados originais protegidos: arquivos 0444 e diretórios 0555.
- Tentativa de criar arquivo recusada com PermissionError após retirar os privilégios de superusuário apenas do processo de teste. O processo principal deste ambiente usa root e pode contornar permissões Unix; a proteção depende também do cumprimento das regras do projeto.
- atividades.parquet lido com pandas e pyarrow: 1.254.475 linhas.
- usuarios.csv lido: 64.948 linhas.
- Inventário de linhas, colunas, tipos detectados e vazios em saidas/inventario.md; código em src/inventario.py.
- Git na branch main; dados/, .venv/ e .env ignorados.
- Repositório do grupo (público desde a entrega; este registro é de outubro, quando era privado): https://github.com/rodolforeis-mba/vitaliza-grupo-09. Autenticação concluída; estrutura, código e inventário publicados pela integração GitHub.

## Pendente

- LEIA-ME.md e premissas.md não fazem parte do material recebido; as premissas estão na seção 03 do enunciado (docs/).
- Resolvido em 29/10/2026: enunciado e dicionário em docs/; 11 CSVs confirmados pelo dicionário; comparação com o dicionário em saidas/inventario.md.


## Pacote distribuído

Inclui apenas a estrutura, o código, as dependências e os resultados. Os dados brutos, o ambiente virtual e os segredos não integram o ZIP nem os commits. O arquivo original do data room foi preservado. Recrie o ambiente Python seguindo o README.
