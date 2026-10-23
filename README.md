# Projeto Vitaliza · grupo 9

Projeto do MBA IA for Business do Inteli para estudar a saída de assinantes da Vitaliza e identificar oportunidades de retenção. Data de corte das análises: 30/09/2026.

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

Python 3.12. Crie o ambiente com `python -m venv .venv` e instale as dependências com `python -m pip install -r requirements.txt` após ativá-lo.

Ativação no Linux/macOS: `source .venv/bin/activate`.
Ativação no Windows PowerShell: `.venv\Scripts\Activate.ps1`.
Abra os notebooks com `python -m jupyterlab`.

## Dados e colaboração

Os dados do data room devem ser copiados separadamente para `dados/brutos/`. Dados, ambiente virtual e `.env` não são enviados ao GitHub. Antes de trabalhar, atualize o projeto; ao terminar, revise as alterações antes de commit e push.
