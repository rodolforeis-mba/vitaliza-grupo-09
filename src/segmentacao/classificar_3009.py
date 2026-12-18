"""Classifica a base de 30/09 com o mesmo K-Means de 01/09 (devolutiva 3.3, item 5).

O modelo não é treinado de novo: a padronização, os centros e os nomes são os de 01/09 (kmeans_3_3.py).
Muda só a janela das medidas: agosto e setembro em vez de julho e agosto, e o tempo de assinatura em 01/10.
Quem não treinou nos dois meses vai para "Sem treino", pela mesma regra.
Gera dados/processados/segmentacao/grupos_3009.csv (fora do Git) e saidas/segmentacao/migracao_0109_3009.csv.
Rodar da raiz, depois de src/modelo/base.py: python src/segmentacao/classificar_3009.py
"""
from pathlib import Path
import sys

import pandas as pd
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kmeans_3_3 as K

E = K.E
JANELA_3009 = (pd.Timestamp('2026-08-01'), pd.Timestamp('2026-10-01'))  # agosto e setembro, até o fim de 30/09


def modelo_0109(a):
    """Refaz o ajuste de 01/09 (mesma semente) e devolve padronização, K-Means e nomes dos grupos."""
    t = a[a.treinos_validos.gt(0)]
    esc = StandardScaler().fit(K.medidas(t))
    km = K.ajustar(esc.transform(K.medidas(t)), K.K)
    t = t.assign(rotulo=km.labels_)
    p = t.groupby('rotulo').agg(pct_ate_90d=('tempo_assinatura_dias', lambda s: (s <= 90).mean()),
                                ar_livre=('fracao_ar_livre_validos', 'median'), treinos=('treinos_validos', 'median'))
    return esc, km, K.nomear(p)


def classificar(m, esc, km, nomes):
    """m: user_id, treinos_validos, fracao_ar_livre_validos, tempo_assinatura_dias. Devolve o grupo de cada linha."""
    g = pd.Series(K.SEM_TREINO, index=m.index, dtype=object)
    t = m.treinos_validos.gt(0)
    if t.any():
        g[t] = pd.Series(km.predict(esc.transform(K.medidas(m[t]))), index=m.index[t]).map(nomes)
    return g


def medidas_3009(ids_ini):
    """Treinos válidos de agosto e setembro, com as mesmas regras de limpeza da etapa 3.3."""
    ini_antigo, obs_antigo = E.INI, E.OBS
    E.INI, E.OBS = JANELA_3009
    try:
        a, _ = E.treinos(ids_ini[['user_id']].copy())
    finally:
        E.INI, E.OBS = ini_antigo, obs_antigo
    a = a.merge(ids_ini, on='user_id', validate='one_to_one')
    a['tempo_assinatura_dias'] = (JANELA_3009[1] - a.ini).dt.days
    return a[['user_id', 'ini', 'treinos_validos', 'fracao_ar_livre_validos', 'tempo_assinatura_dias']]


def executar():
    a = K.base()
    esc, km, nomes = modelo_0109(a)
    antigo = pd.read_csv(K.PROC / 'grupos_assinantes.csv').set_index('user_id').grupo
    conf = classificar(a, esc, km, nomes)
    iguais = conf.to_numpy() == a.user_id.map(antigo).to_numpy()
    print(f'Conferência 01/09: {int(iguais.sum())} de {len(a)} no mesmo grupo')
    if not iguais.all():
        raise ValueError('O ajuste refeito não reproduz os grupos de 01/09')

    base = pd.read_parquet(ROOT / 'dados/processados/modelo/base_aplicacao.parquet', columns=['user_id', 'ini'])
    print('Base de 30/09:', len(base), 'assinantes')
    m = medidas_3009(base)
    m['grupo'] = classificar(m, esc, km, nomes)
    m['grupo_0109'] = m.user_id.map(antigo)
    novos = m.ini.ge('2026-09-01')
    print('Entraram em setembro:', int(novos.sum()), '| sem grupo em 01/09:', int(m.grupo_0109.isna().sum()))
    print(m[novos].grupo.value_counts().to_string())
    m.drop(columns='ini').to_csv(K.PROC / 'grupos_3009.csv', index=False)

    mig = (m.assign(grupo_0109=m.grupo_0109.fillna('Entrou em setembro'))
            .groupby(['grupo_0109', 'grupo']).size().rename('assinantes').reset_index())
    mig.to_csv(K.OUT / 'migracao_0109_3009.csv', index=False)
    print(pd.crosstab(m.grupo_0109.fillna('Entrou em setembro'), m.grupo, margins=True).to_string())
    return m


if __name__ == '__main__':
    executar()
