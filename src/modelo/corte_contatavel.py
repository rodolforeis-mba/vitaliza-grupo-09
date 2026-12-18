"""Precisão, recall e lift do corte medidos só no público que de fato recebe contato (revisão de 17/12).

Quem já desligou a renovação não recebe contato (decisão D2). Medir o corte na base toda mistura essas
pessoas, que o modelo acerta com facilidade, e infla precisão e AUC. Aqui o teste de 31/07 é filtrado como a
regra de contato filtra a base de 30/09:
- mensal com a renovação ligada: os N maiores scores vão para WhatsApp, os demais para push e e-mail;
- anual que renova em 30 a 60 dias, com score de 10% ou mais: piloto do CS.
Gera saidas/modelo/corte_contatavel.csv, citado no slide 4 do Board Deck e no Modelo_Preditivo.md.
Rodar da raiz, depois de base.py e treinar.py: python src/modelo/corte_contatavel.py
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / 'dados/processados/modelo'
SAIDA = ROOT / 'saidas/modelo/corte_contatavel.csv'
REGRA = json.loads((ROOT / 'src/modelo/regra_contato.json').read_text(encoding='utf-8'))


def linha(publico, grupo, s, ref):
    """Saída do grupo contra a do público de referência."""
    return {'publico': publico, 'grupo': grupo, 'assinantes': len(s), 'sairam': int(s.saiu_60d.sum()),
            'saida': round(s.saiu_60d.mean(), 4), 'lift': round(s.saiu_60d.mean() / ref.saiu_60d.mean(), 2),
            'recall_no_publico': round(s.saiu_60d.sum() / ref.saiu_60d.sum(), 4),
            'score_minimo': round(s.score.min(), 4), 'score_medio': round(s.score.mean(), 4)}


def main():
    score = pd.read_parquet(PROC / 'score_teste.parquet')
    base = pd.read_parquet(PROC / 'base_teste.parquet',
                           columns=['user_id', 'plano_anual', 'renovacao_desligada', 'anual_renova_60d', 'dias_ate_renovacao'])
    t = score.merge(base, on='user_id', how='left', validate='one_to_one')
    print(f'Teste de 31/07: {len(t)} assinantes depois da junção ({len(score)} scores)')

    m = t[t.plano_anual.eq(0) & t.renovacao_desligada.eq(0)]
    print(f'Mensal com renovação ligada: {len(m)} (saem do filtro {len(t) - len(m)}: anuais e renovação desligada)')
    n = REGRA['whatsapp_por_mes']
    zap = m.nlargest(n, 'score')
    resto = m.drop(zap.index)
    a = t[t.plano_anual.eq(1) & t.renovacao_desligada.eq(0) & t.anual_renova_60d.eq(1)
          & t.dias_ate_renovacao.between(REGRA['anual_dias_min'], REGRA['anual_dias_max'])]
    cs = a[a.score.ge(REGRA['anual_score_min'])]
    print(f'Anual que renova em 30 a 60 dias: {len(a)}; com score de 10% ou mais: {len(cs)}')

    r = pd.DataFrame([
        linha('mensal com renovação ligada', 'todos', m, m),
        linha('mensal com renovação ligada', f'{n} maiores scores (WhatsApp)', zap, m),
        linha('mensal com renovação ligada', 'demais (push e e-mail)', resto, m),
        linha('anual que renova em 30 a 60 dias', 'todos', a, a),
        linha('anual que renova em 30 a 60 dias', 'score de 10% ou mais (piloto do CS)', cs, a),
        linha('base toda', 'todos', t, t),
    ])
    r['auc_no_publico'] = [round(roc_auc_score(m.saiu_60d, m.score), 3), None, None,
                           round(roc_auc_score(a.saiu_60d, a.score), 3) if a.saiu_60d.nunique() > 1 else None, None,
                           round(roc_auc_score(t.saiu_60d, t.score), 3)]
    r.to_csv(SAIDA, index=False)
    print(r.to_string(index=False))
    print('Gerado:', SAIDA.relative_to(ROOT))


if __name__ == '__main__':
    main()
