# Projeto Vitaliza · grupo 8

Projeto do MBA IA for Business do Inteli para estudar a saída de assinantes da Vitaliza e identificar oportunidades de retenção. Data de corte das análises: 30/09/2026.

## Entrega final (20/12/2026)

| Peça | Arquivo | Como gerar |
| --- | --- | --- |
| Board Deck (6 slides e anexos) | [saidas/apresentacao/Vitaliza_Board_Deck.pptx](saidas/apresentacao/Vitaliza_Board_Deck.pptx) | `python src/apresentacao/board_deck.py` |
| Planilha do ROI, com fórmulas | [saidas/roi/Vitaliza_ROI.xlsx](saidas/roi/Vitaliza_ROI.xlsx) · resumo em [ROI_Plano_Retencao.md](docs/relatorios/ROI_Plano_Retencao.md) | `python src/roi/planilha.py` |
| Anexo A · Diário de decisões | [docs/relatorios/Diario_Decisoes.md](docs/relatorios/Diario_Decisoes.md) | — |
| Anexo B · Registro de uso de IA | [docs/relatorios/Registro_Uso_IA.md](docs/relatorios/Registro_Uso_IA.md) | — |
| Modelo de churn em 60 dias | [docs/relatorios/Modelo_Preditivo.md](docs/relatorios/Modelo_Preditivo.md) | `python src/modelo/base.py`, `treinar.py` e `pontuar.py` |
| App de retenção (risco, decisão e mensagem) | `src/app/app.py` · guia em `docs/relatorios/App_Mensagens.md` | `marimo run src/app/app.py` |
| Segmentação e personas | [Segmentacao_KMeans_3_3.md](docs/relatorios/Segmentacao_KMeans_3_3.md) · [Personas_3_4.md](docs/relatorios/Personas_3_4.md) | `python src/segmentacao/kmeans_3_3.py`, `python src/personas/personas_3_4.py` |
| Efeito da campanha de agosto | [Uplift_Campanha_Agosto.md](docs/relatorios/Uplift_Campanha_Agosto.md) | `python src/campanha/uplift_campanha.py` |

Os relatórios das etapas 1 a 3 (`Vitaliza_Etapa*.md`), o mini deck com K=5 e `docs/TRATATIVA_CASE.md` são históricos: ficam como registro do caminho, e a versão atual é a da tabela acima.

## Estrutura

- `docs/`: enunciado, dicionário de dados e premissas.
- `dados/brutos/`: dados originais, preservados sem alterações e fora do Git.
- `dados/processados/`: tabelas intermediárias, fora do Git.
- `notebooks/`: análises em Jupyter.
- `src/`: código Python.
- `saidas/`: resultados e inventário.
- `AGENTS.md`: regras do trabalho.
- `decisoes.md`: registro de decisões de limpeza.

## Ambiente

Ambiente validado com Python 3.12 no Linux e, em 28/11/2026, com Python 3.15 no Windows. No Python 3.15, o PyYAML (usado só pelo JupyterLab) não tem pacote pronto; nesse caso, instale apenas as bibliotecas de análise com `--only-binary=:all:` (ver `decisoes.md`). A instalação no macOS ainda precisa ser validada. Crie o ambiente com `python -m venv .venv` e instale as dependências com `python -m pip install -r requirements.txt` após ativá-lo.

Ativação no Linux/macOS: `source .venv/bin/activate`.
Ativação no Windows PowerShell: `.venv\Scripts\Activate.ps1`.
Abra os notebooks com `python -m jupyterlab`.

## Dados e colaboração

Os dados do data room devem ser copiados separadamente para `dados/brutos/`. Dados, ambiente virtual e `.env` não são enviados ao GitHub. Antes de trabalhar, atualize o projeto; ao terminar, revise as alterações antes de commit e push.

## Entrada dos integrantes

1. O repositório é público. Para contribuir, aceite o convite de colaborador com sua conta do GitHub.
2. Clone o repositório em uma pasta local fora de OneDrive, iCloud ou Google Drive.
3. Crie `dados/brutos/` e `dados/processados/`; copie o data room separadamente, conforme o roteiro da aula.
4. Crie e ative `.venv` e instale `requirements.txt`. Depois proteja os dados originais contra escrita no seu sistema.
5. Abra a pasta no Codex ou Claude Code, leia `AGENTS.md` e valide a leitura das bases.
6. Antes de trabalhar, faça `git pull`; ao terminar, revise e envie somente código, documentação e resultados.

A publicação inicial usou a integração autenticada do GitHub e o navegador. Isso não configura automaticamente o Git, o GitHub CLI ou tokens no computador dos integrantes. Siga os passos 5 a 7 do roteiro se usar o fluxo com `gh` e `.env`.

## Pendências do material

Enunciado e dicionário estão em `docs/` (PDFs e `docs/dicionario_dados.md`); as premissas de negócio estão na seção 03 do enunciado. O data room tem 11 CSVs, o parquet e os heatmaps, como lista o dicionário: o "12 CSVs" do roteiro é divergência do roteiro. O inventário e a comparação com o dicionário estão em `saidas/inventario.md`, e as decisões em `decisoes.md`. `saidas/revisao_roteiro.md` registra a revisão de 22/10/2026, anterior a esses documentos.

## Tratativa do case

O plano de trabalho, as fontes, as regras de tratamento e as pendências estão em [docs/TRATATIVA_CASE.md](docs/TRATATIVA_CASE.md). Consulte esse arquivo ao continuar o case.


## Modelo preditivo

Modelo de saída em 60 dias, comparação, erros e regra de contato em [docs/relatorios/Modelo_Preditivo.md](docs/relatorios/Modelo_Preditivo.md). Para reproduzir: `python src/modelo/base.py`, `python src/modelo/treinar.py` e `python src/modelo/pontuar.py`, nessa ordem.

## App de retenção

Risco, decisão de contato e mensagem por assinante: `python -m marimo run src/app/app.py`. Abre sem chave e sem os dados brutos. Detalhes em [docs/relatorios/App_Mensagens.md](docs/relatorios/App_Mensagens.md).

## Identificação atual do grupo

**MBA Inteli · Grupo 8**

Integrantes (ordem alfabética): **Gabriel, Gabriela, Rodolfo, Tarsila e Thiago**.

[Relatório HTML interativo do Vitaliza](saidas/dashboard/Vitaliza_Relatorio_Final_Interativo.html).

> O nome técnico antigo do repositório (`vitaliza-grupo-09`) permanece no endereço GitHub; a identificação da equipe e dos entregáveis foi atualizada para Grupo 8.
