"""LEGADO: reprodução do modelo original K=5 com sete variáveis. Não usar na entrega corrigida.

A versão vigente está em src/segmentacao/kmeans_3_3.py.

Segue a especificação de docs/relatorios/Vitaliza_Etapa1_Concluida.md e Vitaliza_Etapa2_Modelagem_KMeans.md
(coorte, sete variáveis, log1p com limites do p99,5, StandardScaler, KMeans k-means++, n_init=20, random_state=42).
Confere os tamanhos, o churn e a inércia contra o publicado em saidas/etapa2/ e no HTML final.
Saída por assinante em dados/processados/ (fora do Git). Não altera dados/brutos/.
Execução: python src/etapa2/kmeans_reproducao.py
"""
if __name__ == "__main__":
    raise SystemExit("Script histórico do modelo K=5. Use src/segmentacao/kmeans_3_3.py para a segmentação vigente.")

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'etapa1'))
from regras import assinantes_pagantes

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT = ROOT / 'dados/brutos', ROOT / 'dados/processados'
OBS, CUT = pd.Timestamp('2026-09-01'), pd.Timestamp('2026-10-01')
TIPO = {'run': 'corrida', 'walk': 'caminhada', 'ride': 'pedal', 'strength': 'forca'}
FEATURES = ['treinos_bi_2m', 'dias_ativos_2m', 'sessoes_app_2m', 'treinos_validos_2m',
            'tempo_assinatura_dias', 'tendencia_atividade', 'fracao_ar_livre']
# Limites do p99,5 publicados em saidas/dashboard/dados_agregados_para_html_final.json (modelo.winsorizacao_limites).
LIMITES = {'treinos_bi_2m': 59.0, 'dias_ativos_2m': 39.0, 'sessoes_app_2m': 73.0,
           'treinos_validos_2m': 64.0, 'tempo_assinatura_dias': 2141.41}
NOMES = {0: 'Moderados guiados', 1: 'Frequentes', 2: 'Moderados ao ar livre', 3: 'Pouco ativos', 4: 'Novos em aceleração'}
PUBLICADO = {0: (2374, 85), 1: (5434, 161), 2: (3114, 166), 3: (2082, 243), 4: (1315, 59)}


def coorte():
    """Assinaturas pagantes com início antes de 01/09 e sem fim antes de 01/09; churn = fim em setembro."""
    a = pd.read_csv(RAW / 'assinaturas.csv', dtype='string', keep_default_na=False)
    a['inicio_dt'] = pd.to_datetime(a.inicio, errors='coerce')
    a['fim_dt'] = pd.to_datetime(a.data_fim, errors='coerce')
    u = pd.read_csv(RAW / 'usuarios.csv', dtype='string', keep_default_na=False)
    a = a[assinantes_pagantes(a,u) & a.inicio_dt.lt(OBS) & (a.fim_dt.isna() | a.fim_dt.ge(OBS))]
    co = a[['user_id', 'plano_atual', 'canal_cobranca', 'inicio_dt']].copy()
    co['churn_setembro'] = (a.fim_dt.ge(OBS) & a.fim_dt.lt(CUT)).astype(int).to_numpy()
    co['tempo_assinatura_dias'] = (OBS - co.inicio_dt).dt.days
    print(f'coorte 01/09: {len(co):,} assinaturas, {co.user_id.nunique():,} contas, churn em setembro {co.churn_setembro.sum():,}')
    return co.drop(columns='inicio_dt')


def uso_bi(co):
    """Julho e agosto do uso_mensal; mês sem linha vira zero (decisão da etapa 1)."""
    m = pd.read_csv(RAW / 'uso_mensal.csv')
    for mes, sufixo in [('2026-07', 'jul'), ('2026-08', 'ago')]:
        x = m[m.mes == mes].set_index('user_id')
        for c in ['atividades', 'atividades_ar_livre', 'dias_ativos', 'sessoes_app']:
            co[f'{c}_{sufixo}'] = co.user_id.map(x[c]).fillna(0)
    co['treinos_bi_2m'] = co.atividades_jul + co.atividades_ago
    co['dias_ativos_2m'] = co.dias_ativos_jul + co.dias_ativos_ago
    co['sessoes_app_2m'] = co.sessoes_app_jul + co.sessoes_app_ago
    co['tendencia_atividade'] = (co.atividades_ago - co.atividades_jul) / (co.atividades_ago + co.atividades_jul + 2)
    ar = co.atividades_ar_livre_jul + co.atividades_ar_livre_ago
    co['fracao_ar_livre'] = np.where(co.treinos_bi_2m > 0, ar / co.treinos_bi_2m.where(co.treinos_bi_2m > 0, 1), 0.0)
    return co


def treinos_validos(co):
    """Treinos de julho e agosto no parquet: Garmin −3h, tipos pt/en unificados, sem duração zero e sem
    a segunda cópia de um mesmo treino (mesma conta, tipo e duração, origens diferentes, até 5 minutos)."""
    t = pd.read_parquet(RAW / 'atividades.parquet', columns=['user_id', 'inicio', 'tipo', 'duracao_min', 'origem'])
    t['inicio'] = pd.to_datetime(t.inicio)
    t.loc[t.origem == 'garmin', 'inicio'] -= pd.Timedelta(hours=3)
    t = t[(t.inicio >= '2026-07-01') & (t.inicio < OBS) & t.user_id.isin(set(co.user_id))].copy()
    t['tipo_n'] = t.tipo.replace(TIPO)
    t = t.sort_values(['user_id', 'tipo_n', 'duracao_min', 'inicio'])
    g = t.groupby(['user_id', 'tipo_n', 'duracao_min'])
    copia = g.inicio.diff().dt.total_seconds().div(60).le(5) & (t.origem != g.origem.shift())
    validos = t[~copia & (t.duracao_min > 0)]
    print(f'treinos jul-ago da coorte: {len(t):,}; segundas cópias: {int(copia.sum()):,}; válidos: {len(validos):,}')
    co['treinos_validos_2m'] = co.user_id.map(validos.groupby('user_id').size()).fillna(0)
    return co


def kmeans(co):
    X = co[FEATURES].astype(float).copy()
    for c, lim in LIMITES.items():
        X[c] = np.log1p(X[c].clip(upper=lim))
    Z = StandardScaler().fit_transform(X)
    km = KMeans(n_clusters=5, init='k-means++', n_init=20, max_iter=300, random_state=42).fit(Z)
    co['cluster_id'] = km.labels_
    co['cluster_nome'] = co.cluster_id.map(NOMES)
    print(f'inércia K=5: {km.inertia_:,.0f} (publicado: 34.532)')
    return co


def conferir(co):
    r = co.groupby('cluster_id').churn_setembro.agg(n='size', churn='sum')
    ok = all((r.loc[k, 'n'], r.loc[k, 'churn']) == v for k, v in PUBLICADO.items())
    print(r.assign(churn_pct=(r.churn / r.n * 100).round(2), nome=r.index.map(NOMES)).to_string())
    print('confere com o publicado:', 'sim' if ok else 'NÃO')
    return ok


if __name__ == '__main__':
    raise SystemExit('Script histórico do modelo K=5. Use src/segmentacao/kmeans_3_3.py para a segmentação vigente.')
