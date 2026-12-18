"""Os 4 segmentos de ação do plano (slide 2 do Board Deck): quem recebe qual contato, em 30/09 e no teste.

Segmentos (a mesma regra de regra_contato.json):
1. mensal com renovação ligada e score no topo (WhatsApp);
2. demais mensais com renovação ligada (push e e-mail);
3. anual que renova em 30 a 60 dias, com score de 10% ou mais (piloto do CS);
4. sem contato: renovação já desligada, anual fora da janela e anual da janela com score baixo.
O grupo de controle fica dentro do segmento do qual foi sorteado. Receita mensal bruta: mensal R$ 39,90; anual R$ 299,90 ÷ 12.
Gera saidas/modelo/segmentos_acao.csv. Rodar da raiz, depois de pontuar.py: python src/modelo/segmentos_acao.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / 'dados/processados/modelo'
REGRA = json.loads((ROOT / 'src/modelo/regra_contato.json').read_text(encoding='utf-8'))
NOMES = ['1 · Mensal, renovação ligada, maior risco', '2 · Mensal, renovação ligada, demais',
         '3 · Anual a 30–60 dias da renovação, score ≥ 10%', '4 · Sem contato']
DECISAO = ['WhatsApp com o desafio do perfil', 'Push e e-mail com o desafio do perfil',
           'Piloto do CS: plano personalizado ou pausa', 'Não contatar']


def segmentar(x, corte):
    mensal = x.plano_anual.eq(0) & x.renovacao_desligada.eq(0)
    anual = (x.plano_anual.eq(1) & x.renovacao_desligada.eq(0) & x.anual_renova_60d.eq(1)
             & x.dias_ate_renovacao.between(REGRA['anual_dias_min'], REGRA['anual_dias_max']) & x.score.ge(REGRA['anual_score_min']))
    return np.select([mensal & x.score.ge(corte), mensal, anual], NOMES[:3], NOMES[3])


def main():
    x = pd.read_parquet(PROC / 'score_3009.parquet')
    corte = x.loc[x.canal_contato.eq('WhatsApp'), 'score'].min()
    print(f'Base de 30/09: {len(x)}; score mínimo do WhatsApp: {corte:.4f}')
    x['segmento'] = segmentar(x, corte)
    x['receita'] = np.where(x.plano_anual.eq(1), 299.90 / 12, 39.90)

    s = pd.read_parquet(PROC / 'score_teste.parquet')
    t = s.merge(pd.read_parquet(PROC / 'base_teste.parquet', columns=['user_id', 'plano_anual', 'renovacao_desligada',
                                                                       'anual_renova_60d', 'dias_ate_renovacao']),
                on='user_id', validate='one_to_one')
    m = t[t.plano_anual.eq(0) & t.renovacao_desligada.eq(0)]
    corte_teste = m.nlargest(REGRA['whatsapp_por_mes'], 'score').score.min()
    t['segmento'] = segmentar(t, corte_teste)
    print(f'Teste de 31/07: {len(t)}; score mínimo dos {REGRA["whatsapp_por_mes"]} maiores do mensal: {corte_teste:.4f}')

    r = x.groupby('segmento').agg(assinantes_3009=('user_id', 'size'), score_medio=('score', 'mean'), score_minimo=('score', 'min'),
                                  contatados=('decisao', lambda d: d.str.startswith('contatar').sum()),
                                  controle=('grupo_teste', lambda g: g.eq('controle').sum()), receita_mensal=('receita', 'sum'))
    r = r.join(t.groupby('segmento').agg(assinantes_teste=('user_id', 'size'), saida_teste=('saiu_60d', 'mean')))
    r = r.reindex(NOMES).reset_index()
    r['decisao'] = DECISAO
    if r.assinantes_3009.sum() != len(x) or r.assinantes_teste.sum() != len(t):
        raise ValueError('Segmentos não somam a base')
    r.round(4).to_csv(ROOT / 'saidas/modelo/segmentos_acao.csv', index=False)
    print(r.round(4).to_string(index=False))


if __name__ == '__main__':
    main()
