# Projeto Vitaliza · Grupo 8

Projeto do MBA IA for Business do Inteli (Módulo 2) sobre a saída de assinantes da Vitaliza: quem sai, por quê e em quem vale a pena agir. Data de corte das análises: 30/09/2026.

**Integrantes (ordem alfabética):** Gabriel, Gabriela, Rodolfo, Tarsila e Thiago.

> O endereço do repositório (`vitaliza-grupo-09`) é um nome técnico antigo; o grupo é o 8.

## Para a avaliação: onde está cada critério

| Trilha · critério | Onde ver |
| --- | --- |
| **Negócios · Segmentação e estratégia de intervenção (40%)** | Board Deck: resumo executivo, slides 2 (segmentos), 3 (personas), 5 e 6 e anexo A1b · [4 segmentos de ação](saidas/modelo/segmentos_acao.csv) · [regra de contato](src/modelo/regra_contato.json) (uma oferta por persona, grupo de controle) · [Personas_3_4.md](docs/relatorios/Personas_3_4.md) · [score por persona](saidas/modelo/score_por_persona.csv) · [Uplift_Campanha_Agosto.md](docs/relatorios/Uplift_Campanha_Agosto.md) |
| **Negócios · ROI da retenção (40%)** | [Vitaliza_ROI.xlsx](saidas/roi/Vitaliza_ROI.xlsx) (fórmulas abertas: LTV, custo por canal, tokens e servidor, três cenários, payback, KPIs e plano em ondas) · [ROI_Plano_Retencao.md](docs/relatorios/ROI_Plano_Retencao.md) · Board Deck: resumo executivo e slides 6 e 7 |
| **Negócios · Alinhamento ambidestro (20%)** | O mesmo score, segmento e oferta passam por [regra_contato.json](src/modelo/regra_contato.json), [briefing.json](src/app/briefing.json) (briefing de GenAI editado por Negócios) e o app · [Diario_Decisoes.md](docs/relatorios/Diario_Decisoes.md) |
| **Diagnóstico · Por que o churn subiu** | [Diagnostico_Causas_Churn.md](docs/relatorios/Diagnostico_Causas_Churn.md): preço do mensal, mais anuais no aniversário e falha de GPS no Android; Board Deck, anexo A5 |
| **Tecnologia · Visão executiva** | [Resumo_Executivo_Tecnologia.md](docs/relatorios/Resumo_Executivo_Tecnologia.md): do grupo e do score até a mensagem, em duas páginas |
| **Tecnologia · Modelo preditivo de churn (40%)** | [Modelo_Preditivo.md](docs/relatorios/Modelo_Preditivo.md) com 7 gráficos em `saidas/modelo/`: [comparação e AUC](docs/relatorios/Modelo_Preditivo.md#comparação-dos-modelos), matriz de confusão, [importância das variáveis](docs/relatorios/Modelo_Preditivo.md#o-que-mais-pesa), [análise de erros](docs/relatorios/Modelo_Preditivo.md#onde-o-modelo-erra) e [precisão × recall](docs/relatorios/Modelo_Preditivo.md#precisão-e-recall-qual-corte-usar), com o corte no público que recebe contato ([corte_contatavel.csv](saidas/modelo/corte_contatavel.csv)) · código em `src/modelo/` · Board Deck, anexo A1 |
| **Tecnologia · Integração preditivo-generativo (40%)** | [App_Mensagens.md](docs/relatorios/App_Mensagens.md#mensagem-com-ia): o prompt é montado em [mensagem.py](src/app/mensagem.py) com persona, faixa e score de risco, plano, uso e objetivo; validação de tom e termos proibidos · [mensagens geradas](src/app/demonstracao/mensagens.json) |
| **Tecnologia · Adequação ao problema (20%)** | App em `src/app/` (abre sem chave e sem dados brutos, ver abaixo) · testes em `tests/` · Board Deck, anexo A2 (captura da tela) |
| **Anexos do Board Deck** | A · [Diario_Decisoes.md](docs/relatorios/Diario_Decisoes.md) · B · [Registro_Uso_IA.md](docs/relatorios/Registro_Uso_IA.md) · planilha do ROI acima |

**Sobre a API de IA:** o professor de Tecnologia, Prof. Cesar, dispensou em aula a chamada à API na entrega (16–17/12). As mensagens da demonstração foram geradas antes, com o mesmo prompt do app, e ficam salvas em `src/app/demonstracao/mensagens.json`. Com uma chave `ANTHROPIC_API_KEY` no `.env`, o app também gera ao vivo (Diário, entrada 3). Essa chamada ao vivo usa o mesmo prompt e a mesma validação; nos testes, ela roda com um cliente simulado, porque nenhuma chave real foi usada na entrega.

## Entrega final (20/12/2026)

| Peça | Arquivo | Como gerar |
| --- | --- | --- |
| Diagnóstico das causas | [saidas/diagnostico/](saidas/diagnostico/) | `python src/diagnostico/painel_churn.py` e `causas_churn.py` |
| Resumo executivo de Tecnologia | [docs/relatorios/Resumo_Executivo_Tecnologia.md](docs/relatorios/Resumo_Executivo_Tecnologia.md) | — |
| Board Deck (capa, resumo executivo, 7 slides e anexos) | [saidas/apresentacao/Vitaliza_Board_Deck.pptx](saidas/apresentacao/Vitaliza_Board_Deck.pptx) · [PDF para leitura](saidas/apresentacao/Vitaliza_Board_Deck.pdf) | `python src/apresentacao/board_deck.py` |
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
- `notebooks/`: vazio. As análises estão em scripts de `src/`, que geram os arquivos de `saidas/`.
- `src/`: código Python.
- `saidas/`: resultados e inventário.
- `AGENTS.md`: regras do trabalho.
- `decisoes.md`: registro de decisões de limpeza.

## Ambiente

Ambiente validado com Python 3.12 no Linux e, em 28/11/2026, com Python 3.15 no Windows. No Python 3.15, o PyYAML (usado só pelo JupyterLab) não tem pacote pronto; nesse caso, instale apenas as bibliotecas de análise com `--only-binary=:all:` (ver `decisoes.md`). A instalação no macOS ainda precisa ser validada. Crie o ambiente com `python -m venv .venv` e instale as dependências com `python -m pip install -r requirements.txt` após ativá-lo.

Ativação no Linux/macOS: `source .venv/bin/activate`.
Ativação no Windows PowerShell: `.venv\Scripts\Activate.ps1`.

## Como rodar

**App (não precisa dos dados brutos nem de chave):**

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m marimo run src/app/app.py
```

O app usa uma amostra sintética (`src/app/demonstracao/`), porque o repositório é público e não guarda dados de assinantes. Os pesos da regressão logística ficam em `src/app/demonstracao/modelo.json`.

**Testes:** `python -m unittest discover -s tests`. Sem os dados brutos, um teste é pulado.

**Modelo, ROI e deck a partir dos dados:** copie o data room para `dados/brutos/` e rode, nesta ordem, `src/segmentacao/kmeans_3_3.py`, `src/modelo/base.py`, `treinar.py`, `src/segmentacao/classificar_3009.py`, `src/modelo/pontuar.py`, `corte_referencia.py`, `corte_contatavel.py`, `segmentos_acao.py` e `graficos.py`; depois `src/diagnostico/painel_churn.py`, `causas_churn.py`, `src/roi/ondas_publico.py`, `src/roi/planilha.py` e `src/apresentacao/board_deck.py`.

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

## Material de referência

Enunciado e dicionário estão em `docs/` (PDFs e `docs/dicionario_dados.md`); as premissas de negócio estão na seção 03 do enunciado. O data room tem 11 CSVs, o parquet e os heatmaps, como lista o dicionário: o "12 CSVs" do roteiro é divergência do roteiro. O inventário e a comparação com o dicionário estão em `saidas/inventario.md`, e as decisões em `decisoes.md`. `saidas/revisao_roteiro.md` registra a revisão de 22/10/2026, anterior a esses documentos.

[Relatório HTML interativo da etapa 1](saidas/dashboard/Vitaliza_Relatorio_Final_Interativo.html) · [entrega de Negócios da semana 5](docs/entregas/Vitaliza_G8_Entrega_Negocios_Semana5.pdf) · [plano de trabalho inicial](docs/TRATATIVA_CASE.md) (histórico).
