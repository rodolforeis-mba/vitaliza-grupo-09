"""Compara o corte de referência (score de 50% ou mais) com o corte pela capacidade do mês.

Usa o teste de 31/07 gerado por treinar.py (score_teste.parquet) e a base de teste (base_teste.parquet).
Gera saidas/modelo/corte_referencia.csv, citado no slide 4 do Board Deck.
Rodar da raiz, depois de base.py e treinar.py: python src/modelo/corte_referencia.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / 'dados/processados/modelo'
SAIDA = ROOT / 'saidas/modelo/corte_referencia.csv'


def resumo(nome, t, dentro):
    s = t[dentro]
    return {
        'corte': nome,
        'contatados': len(s),
        'score_minimo': round(s.score.min(), 4),
        'sairam': int(s.saiu_60d.sum()),
        'precisao': round(s.saiu_60d.mean(), 4),
        'recall': round(s.saiu_60d.sum() / t.saiu_60d.sum(), 4),
        'renovacao_ja_desligada': int(s.renovacao_desligada.sum()),
        'parte_desligada': round(s.renovacao_desligada.mean(), 4),
    }


def main():
    score = pd.read_parquet(PROC / 'score_teste.parquet')
    base = pd.read_parquet(PROC / 'base_teste.parquet')[['user_id', 'renovacao_desligada']]
    t = score.merge(base, on='user_id', how='left', validate='one_to_one')
    print(f'Teste de 31/07: {len(score)} scores, {len(base)} na base, {len(t)} depois da junção; '
          f'{int(t.renovacao_desligada.isna().sum())} sem a variável de renovação')
    ordem = t.score.rank(ascending=False, method='first')
    linhas = [
        resumo('Referência: score de 50% ou mais', t, t.score >= 0.5),
        resumo('600 maiores scores', t, ordem <= 600),
        resumo('Adotado: 1.800 maiores scores (capacidade do mês)', t, ordem <= 1800),
    ]
    r = pd.DataFrame(linhas)
    r.to_csv(SAIDA, index=False)
    print(r.to_string(index=False))
    print('Gerado:', SAIDA.relative_to(ROOT))


if __name__ == '__main__':
    main()
