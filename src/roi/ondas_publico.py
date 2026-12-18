"""Plano em ondas · tamanho dos públicos e taxas de base das ondas 2 e 3 (dados até 30/09/2026).

Onda 2: mensais que acabam de desligar a renovação automática (gatilho diário, oferta para religar).
Onda 3: anuais com a renovação desligada que vencem em até 60 dias (CS, oferta para religar).

Para cada público: quantos entram por ciclo de 60 dias, quantos religam sem contato em 60 dias (base da
comparação com o controle) e quantos saem no teste de 31/07. A onda 1 é o plano atual (aba Cenários).

Entradas: dados/brutos/eventos_assinatura.csv; dados/processados/modelo/score_3009.parquet e base_teste.parquet.
Saídas: saidas/roi/ondas_publico.csv e saidas/roi/renovacoes_anual_por_mes.csv.
Execução: python src/roi/ondas_publico.py (antes de src/roi/planilha.py)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'dados/brutos'
PROC = ROOT / 'dados/processados/modelo'
OUT = ROOT / 'saidas/roi'


def main():
    e = pd.read_csv(RAW / 'eventos_assinatura.csv', dtype=str, keep_default_na=False,
                    usecols=['user_id', 'data_hora', 'evento', 'plano'])
    print(f'eventos_assinatura.csv: {len(e):,} linhas')
    e['d'] = pd.to_datetime(e.data_hora.str[:10])
    e = e[e.d < '2026-10-01']
    desl = e[(e.evento == 'renovacao_automatica_desligada') & (e.plano != '')]
    print(f'desligamentos com plano (sem os do teste grátis): {len(desl):,}')

    # religação espontânea em até 60 dias, para desligamentos de jul/2025 a jul/2026 (60 dias completos até o corte)
    jan = desl[(desl.d >= '2025-07-01') & (desl.d < '2026-08-01')]
    rel = e[e.evento == 'renovacao_automatica_religada'][['user_id', 'd']].rename(columns={'d': 'd_rel'})
    j = jan.merge(rel, on='user_id', how='left')
    j['religou'] = (j.d_rel > j.d) & (j.d_rel <= j.d + pd.Timedelta(days=60))
    j = j.groupby(['user_id', 'd', 'plano']).religou.max().reset_index()
    print(f'junção desligamentos × religações: {len(jan):,} desligamentos → {len(j):,} (sem duplicar)')
    religa = j.groupby('plano').religou.mean()

    # mensais que desligam por ciclo: ritmo de agosto e setembro de 2026 (depois do efeito do preço)
    m = desl[(desl.plano == 'mensal') & (desl.d >= '2026-08-01')]
    por_mes = desl[desl.plano == 'mensal'].groupby(desl.d.dt.strftime('%Y-%m')).size()
    print('mensais que desligaram por mês (abr-set/2026):', por_mes.loc['2026-04':].to_dict())

    s = pd.read_parquet(PROC / 'score_3009.parquet')
    t = pd.read_parquet(PROC / 'base_teste.parquet')
    anual_desl = s[s.plano_anual.eq(1) & s.renovacao_desligada.eq(1) & (s.dias_ate_renovacao <= 60)]
    saida_m = t[t.plano_anual.eq(0) & t.renovacao_desligada.eq(1)].saiu_60d.mean()
    saida_a = t[t.plano_anual.eq(1) & t.renovacao_desligada.eq(1) & (t.dias_ate_renovacao <= 60)].saiu_60d.mean()

    linhas = [
        {'onda': 2, 'publico': 'Mensal que acabou de desligar a renovação', 'elegiveis_ciclo': len(m),
         'religa_sem_contato_60d': round(religa['mensal'], 4), 'saida_teste_60d': round(saida_m, 4),
         'fonte': 'eventos_assinatura.csv: desligamentos de ago-set/2026; religação de jul/25-jul/26; teste de 31/07'},
        {'onda': 3, 'publico': 'Anual com renovação desligada, vence em até 60 dias', 'elegiveis_ciclo': len(anual_desl),
         'religa_sem_contato_60d': round(religa['anual'], 4), 'saida_teste_60d': round(saida_a, 4),
         'fonte': 'score_3009.parquet (30/09); religação de jul/25-jul/26; teste de 31/07'},
    ]
    o = pd.DataFrame(linhas)
    print(o.to_string(index=False))
    OUT.mkdir(parents=True, exist_ok=True)
    o.to_csv(OUT / 'ondas_publico.csv', index=False)

    a = s[s.plano_anual.eq(1)]
    r = a.groupby(pd.to_datetime(a.proxima_renovacao).dt.strftime('%Y-%m')).agg(
        renovam=('user_id', 'size'), ja_desligaram_em_3009=('renovacao_desligada', 'sum')).reset_index()
    r = r.rename(columns={'proxima_renovacao': 'mes'})
    r.to_csv(OUT / 'renovacoes_anual_por_mes.csv', index=False)
    print(r.head(6).to_string(index=False))


if __name__ == '__main__':
    main()
