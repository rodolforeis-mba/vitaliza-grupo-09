"""T1 · Base de modelagem: uma linha por assinante pagante ativo em cada retrato.

Retratos: 31/05/2026 (treino), 31/07/2026 (teste) e 30/09/2026 (aplicação).
Alvo: a assinatura terminou nos 60 dias seguintes ao retrato (mesma conta da Aula 6).
Todo atributo usa somente o que se sabia até 23:59 do dia do retrato, em horário de Brasília.

Executar da raiz: python src/modelo/base.py
Grava as bases por assinante em dados/processados/modelo/ (fora do Git) e as contagens em saidas/modelo/.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/eda'))
sys.path.insert(0, str(ROOT / 'src/etapa1'))
import eda_perfil_assinantes as E
from regras import assinantes_pagantes

RAW = ROOT / 'dados/brutos'
PROC = ROOT / 'dados/processados/modelo'
OUT = ROOT / 'saidas/modelo'
HORIZONTE = 60
RETRATOS = {'treino': '2026-05-31', 'teste': '2026-07-31', 'aplicacao': '2026-09-30'}
CORTE = pd.Timestamp('2026-09-30')
TEMAS = ['saude', 'estetica', 'performance', 'social', 'mente']

# Grupos de atributos: usados na importância e nos motivos de cada assinante.
GRUPOS = {
    'Plano e momento da renovação': ['plano_anual', 'anual_renova_60d', 'dias_ate_renovacao'],
    'Tempo de assinatura': ['tempo_casa_dias'],
    'Frequência de treino': ['treinos_30d', 'treinos_31_60d', 'queda_treinos', 'dias_sem_treinar', 'sem_treino_60d'],
    'Tipo de treino': ['parcela_ar_livre'],
    'Uso do app': ['sessoes_app_mes'],
    'Renovação desligada': ['renovacao_desligada'],
    'Cobrança': ['recusas_90d', 'carencia_90d'],
    'Canal de pagamento': ['canal_app_store', 'canal_google_play', 'canal_web_cartao'],
    'Suporte': ['tickets_90d'],
    'Perfil declarado': ['idade'] + [f'objetivo_{t}' for t in TEMAS],
}
ATRIBUTOS = [c for g in GRUPOS.values() for c in g]


def carregar():
    """Lê só os arquivos que o modelo usa e converte os horários para Brasília."""
    d = {n: E.ler(f'{n}.csv') for n in ['usuarios', 'assinaturas', 'eventos_assinatura', 'pagamentos',
                                        'uso_mensal', 'onboarding', 'tickets_suporte']}
    d['eventos_assinatura']['dt'] = E.local(d['eventos_assinatura'].data_hora)
    d['pagamentos']['dt'] = E.local(d['pagamentos'].data_hora)
    d['tickets_suporte']['dt'] = E.local(d['tickets_suporte'].aberto_em)
    d['onboarding']['dt'] = E.local(d['onboarding'].respondido_em)
    a = d['assinaturas']
    a['ini'], a['fim'] = pd.to_datetime(a.inicio), pd.to_datetime(a.data_fim, errors='coerce')
    d['assinaturas'] = a[assinantes_pagantes(a, d['usuarios'])].copy()
    print('assinaturas pagantes (sem cortesia e contas internas):', len(d['assinaturas']))
    t = pd.read_parquet(RAW / 'atividades.parquet', columns=['user_id', 'inicio', 'tipo', 'duracao_min', 'distancia_km', 'origem'])
    t['inicio_dt'] = pd.to_datetime(t.inicio, errors='coerce')
    t.loc[t.origem.eq('garmin'), 'inicio_dt'] -= pd.Timedelta(hours=3)
    d['atividades'] = t
    return d


def ativos(a, retrato):
    """Assinaturas que começaram até o dia do retrato e não tinham terminado nele."""
    return a[a.ini.le(retrato) & (a.fim.isna() | a.fim.gt(retrato))].copy()


def proxima_renovacao(ultimo_pagamento, anual, retrato):
    """Próxima cobrança depois do retrato, contando ciclos a partir do último início ou renovação."""
    saida = []
    for u, an in zip(pd.to_datetime(ultimo_pagamento), anual):
        passo, k = (12 if an else 1), 1
        p = u + pd.DateOffset(months=passo)
        while p <= retrato:
            k += 1
            p = u + pd.DateOffset(months=passo * k)
        saida.append(p)
    return pd.Series(pd.to_datetime(saida), index=ultimo_pagamento.index)


def treinos(t, ids, retrato):
    """Treinos válidos nos 60 dias até o retrato, sem as cópias app + relógio (regra do item 3.2)."""
    fim = retrato + pd.Timedelta(days=1)
    ini = fim - pd.Timedelta(days=60)
    v = t[t.user_id.isin(ids) & t.inicio_dt.ge(ini - pd.Timedelta(minutes=5)) & t.inicio_dt.lt(fim)].copy()
    v['tipo_n'] = v.tipo.astype('string').str.strip().str.lower().replace(E.TIPO)
    v = v.sort_values('inicio_dt', kind='stable').reset_index(drop=True)
    v['copia'] = False
    eleg = v[v.duracao_min.gt(0) & v.tipo_n.notna() & v.origem.notna()]
    # cópia exige duas fontes: quem registra por uma só não precisa ser comparado
    eleg = eleg[eleg.groupby(['user_id', 'tipo_n', 'duracao_min']).origem.transform('nunique').gt(1)]
    v.loc[eleg.index, 'copia'] = E.marcar_copias(eleg)
    v = v[v.inicio_dt.ge(ini)]
    n, copias = len(v), int(v.copia.sum())
    v = v[~v.copia & v.duracao_min.gt(0)]
    print(f'  treinos na janela: {n:,} | cópias: {copias:,} | válidos: {len(v):,}')
    v['recente'] = v.inicio_dt.ge(fim - pd.Timedelta(days=30))
    v['ar_livre'] = v.tipo_n.isin(['corrida', 'caminhada', 'pedal'])
    g = v.groupby('user_id')
    return pd.DataFrame({'treinos_30d': g.recente.sum(), 'treinos_60d': g.size(), 'ar_livre_60d': g.ar_livre.sum(),
                         'ultimo_treino': g.inicio_dt.max()})


def retrato(d, data):
    r = pd.Timestamp(data)
    fim_dia = r + pd.Timedelta(days=1)
    x = ativos(d['assinaturas'], r)
    if x.user_id.duplicated().any():
        raise ValueError('Conta com mais de uma assinatura ativa no retrato')
    n = len(x)
    print(f'retrato {r:%d/%m/%Y}: {n:,} pagantes ativos')
    x = x.set_index('user_id')
    mapa = lambda s, falta=0: pd.Series(x.index.map(s), index=x.index).fillna(falta).astype(float)

    # alvo: só existe quando os 60 dias cabem antes do corte dos dados
    limite = r + pd.Timedelta(days=HORIZONTE)
    x['saiu_60d'] = x.fim.between(fim_dia, limite).astype(float) if limite <= CORTE else np.nan

    # plano, canal e renovação pelos eventos até o retrato
    e = d['eventos_assinatura']
    e = e[e.dt.lt(fim_dia) & e.user_id.isin(x.index)].sort_values('dt', kind='stable')
    pg = e[e.evento.isin(['assinatura_iniciada', 'renovacao']) & e.plano.isin(['mensal', 'anual'])].drop_duplicates('user_id', keep='last').set_index('user_id')
    pg = pg[pg.dt.ge(x.ini.reindex(pg.index) - pd.Timedelta(days=1))]  # evento de assinatura anterior não vale
    sem_evento = ~x.index.isin(pg.index)
    print('  sem evento de início ou renovação até o retrato (usa o cadastro da assinatura):', int(sem_evento.sum()))
    x['plano'] = pd.Series(x.index.map(pg.plano), index=x.index).fillna(x.plano_atual)
    x['canal'] = pd.Series(x.index.map(pg.canal_cobranca), index=x.index).fillna(x.canal_cobranca)
    x['ultimo_ciclo'] = pd.Series(x.index.map(pg.dt), index=x.index).fillna(x.ini)
    x['plano_anual'] = x.plano.eq('anual').astype(int)
    x['proxima_renovacao'] = proxima_renovacao(x.ultimo_ciclo, x.plano_anual.eq(1), r)
    x['dias_ate_renovacao'] = (x.proxima_renovacao.dt.normalize() - r).dt.days
    x['anual_renova_60d'] = (x.plano_anual.eq(1) & x.dias_ate_renovacao.le(HORIZONTE)).astype(int)
    for c in ['app_store', 'google_play', 'web_cartao']:
        x[f'canal_{c}'] = x.canal.eq(c).astype(int)
    x['tempo_casa_dias'] = (r - x.ini).dt.days
    sit = e[e.evento.isin(['renovacao_automatica_desligada', 'renovacao_automatica_religada', 'renovacao', 'assinatura_iniciada'])]
    x['renovacao_desligada'] = mapa(sit.groupby('user_id').evento.last().eq('renovacao_automatica_desligada')).astype(int)
    desde = fim_dia - pd.Timedelta(days=90)
    x['carencia_90d'] = mapa(e[e.evento.eq('periodo_carencia') & e.dt.ge(desde)].groupby('user_id').size())
    p = d['pagamentos']
    x['recusas_90d'] = mapa(p[p.status.eq('recusado') & p.dt.ge(desde) & p.dt.lt(fim_dia)].groupby('user_id').size())
    k = d['tickets_suporte']
    x['tickets_90d'] = mapa(k[k.dt.ge(desde) & k.dt.lt(fim_dia)].groupby('user_id').size())

    # treinos (app e relógio) e aberturas do app
    t = treinos(d['atividades'], set(x.index), r)
    x['treinos_30d'] = mapa(t.treinos_30d)
    x['treinos_60d'] = mapa(t.treinos_60d)
    x['treinos_31_60d'] = x.treinos_60d - x.treinos_30d
    x['queda_treinos'] = (x.treinos_31_60d - x.treinos_30d) / (x.treinos_60d + 2)
    x['sem_treino_60d'] = x.treinos_60d.eq(0).astype(int)
    dias = (fim_dia - pd.to_datetime(t.ultimo_treino).astype('datetime64[ns]')).dt.days
    x['dias_sem_treinar'] = mapa(dias, falta=60)
    # sem treino não há parcela: recebe o valor central e a ausência fica em sem_treino_60d
    parcela = mapa(t.ar_livre_60d) / x.treinos_60d.where(x.treinos_60d.gt(0))
    x['parcela_ar_livre'] = parcela.fillna(0.5)
    u = d['uso_mensal']
    u = u[u.mes.eq(f'{r:%Y-%m}')].set_index('user_id')
    x['sessoes_app_mes'] = mapa(pd.to_numeric(u.sessoes_app, errors='coerce')).clip(lower=0)

    # perfil declarado
    us = d['usuarios'].set_index('user_id')
    idade = (r - pd.to_datetime(pd.Series(x.index.map(us.data_nascimento), index=x.index), errors='coerce')).dt.days / 365.2425
    x['idade'] = idade.where(idade.between(14, 100))
    print('  idade ausente ou inválida (recebe 46, mediana da base no item 3.3):', int(x.idade.isna().sum()))
    x['idade'] = x.idade.fillna(46)
    o = d['onboarding']
    o = o[o.dt.lt(fim_dia)].sort_values('dt', kind='stable').drop_duplicates('user_id', keep='last').set_index('user_id')
    x['objetivo'] = pd.Series(x.index.map(o.objetivo_texto), index=x.index).fillna('')
    x['objetivo'] = x.objetivo.map({s: E.tema_objetivo(s) for s in x.objetivo.unique()})
    for t_ in TEMAS:
        x[f'objetivo_{t_}'] = x.objetivo.eq(t_).astype(int)

    if len(x) != n or x[ATRIBUTOS].isna().any().any():
        raise ValueError('Junção mudou o número de linhas ou deixou atributo vazio')
    fixas = ['assinatura_id', 'ini', 'fim', 'plano', 'canal', 'proxima_renovacao', 'objetivo', 'treinos_60d', 'saiu_60d']
    return x[fixas + ATRIBUTOS].reset_index()


def executar():
    PROC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    d = carregar()
    linhas = []
    for nome, data in RETRATOS.items():
        x = retrato(d, data)
        x.to_parquet(PROC / f'base_{nome}.parquet', index=False)
        for rot, f in [('todos', x.plano.notna()), ('mensal', x.plano.eq('mensal')),
                       ('anual que renova em 60 dias', x.anual_renova_60d.eq(1)),
                       ('anual fora da renovação', x.plano.eq('anual') & x.anual_renova_60d.eq(0)),
                       ('renovação ligada', x.renovacao_desligada.eq(0)), ('renovação desligada', x.renovacao_desligada.eq(1))]:
            s = x[f]
            linhas.append({'base': nome, 'retrato': data, 'recorte': rot, 'assinantes': len(s),
                           'saidas_60d': s.saiu_60d.sum() if s.saiu_60d.notna().any() else np.nan,
                           'pct_saida': 100 * s.saiu_60d.mean()})
    c = pd.DataFrame(linhas)
    c.round(2).to_csv(OUT / 'base_contagens.csv', index=False)
    print(c.round(2).to_string(index=False))


if __name__ == '__main__':
    executar()
