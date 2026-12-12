"""Item 3.3: K-Means dos assinantes pagantes em 01/09/2026 com as três medidas aprovadas pelo grupo.

Medidas (julho e agosto): treinos válidos (raiz quadrada), parcela dos treinos ao ar livre e tempo de
assinatura (logaritmo), padronizadas. Quem não treinou nos dois meses forma um grupo à parte, antes do
K-Means, porque não tem parcela ao ar livre. A saída de setembro só é cruzada depois de fixar os grupos.
Executar da raiz: python src/segmentacao/kmeans_3_3.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/eda'))
import eda_perfil_assinantes as E

OUT = ROOT / 'saidas/segmentacao'
PROC = ROOT / 'dados/processados/segmentacao'
K = 4                     # escolhido pelas quatro lentes; ver escolha_k.csv e o relatório
SEMENTE = 42
SEM_TREINO = 'Sem treino'
ORDEM = ['Frequentes ao ar livre', 'Treino em ambiente fechado', 'Esporádicos ao ar livre', 'Novos', SEM_TREINO]
MEDIDAS = ['treinos_validos', 'fracao_ar_livre_validos', 'tempo_assinatura_dias']


def medidas(t):
    """Matriz do K-Means antes da padronização."""
    return np.column_stack([np.sqrt(t.treinos_validos.astype(float)),
                            t.fracao_ar_livre_validos.astype(float),
                            np.log1p(t.tempo_assinatura_dias.astype(float))])


def renovacao_desligada(e, ids, data=E.OBS):
    """Situação da renovação automática na data: vale o último evento que liga ou desliga a renovação."""
    ev = ['renovacao_automatica_desligada', 'renovacao_automatica_religada', 'renovacao', 'assinatura_iniciada']
    e = e[e.evento.isin(ev) & e.user_id.isin(set(ids))].copy()
    e['dt'] = E.local(e.data_hora)
    e = e[e.dt.lt(data)].sort_values('dt', kind='stable')
    ultimo = e.groupby('user_id').evento.last()
    return pd.Series(ids).map(ultimo).eq('renovacao_automatica_desligada').to_numpy()


def nomear(perfil):
    """Nome de cada grupo pelos números do próprio grupo, para não depender da numeração do K-Means.
    perfil: índice = rótulo do K-Means; colunas pct_ate_90d, ar_livre e treinos (medianas)."""
    p = perfil.copy()
    nomes = {p.pct_ate_90d.idxmax(): 'Novos'}
    resto = p.drop(index=list(nomes))
    nomes[resto.ar_livre.idxmin()] = 'Treino em ambiente fechado'
    resto = resto.drop(index=resto.ar_livre.idxmin())
    nomes[resto.treinos.idxmax()] = 'Frequentes ao ar livre'
    nomes[resto.treinos.idxmin()] = 'Esporádicos ao ar livre'
    if len(set(nomes.values())) != len(p):
        raise ValueError('Regra de nomes não cobre os grupos; revisar K ou a regra')
    return nomes


def ajustar(Z, k, semente=SEMENTE):
    return KMeans(n_clusters=k, init='k-means++', n_init=20, max_iter=300, random_state=semente).fit(Z)


def estabilidade(Z, rotulos, k, rodadas=10):
    """ARI entre o resultado completo e K-Means treinados em 80% da base, aplicados à base toda."""
    rng = np.random.default_rng(0)
    r = []
    for i in range(rodadas):
        idx = rng.choice(len(Z), int(.8 * len(Z)), replace=False)
        r.append(adjusted_rand_score(rotulos, ajustar(Z[idx], k, i).predict(Z)))
    return np.mean(r), np.min(r)


def escolher_k(Z):
    linhas = []
    for k in range(2, 9):
        km = ajustar(Z, k)
        media, minimo = estabilidade(Z, km.labels_, k)
        n = np.bincount(km.labels_)
        linhas.append({'k': k, 'inercia': km.inertia_, 'silhueta': silhouette_score(Z, km.labels_),
                       'estabilidade_media': media, 'estabilidade_minima': minimo,
                       'menor_grupo': n.min(), 'menor_grupo_pct': 100 * n.min() / len(Z)})
        print(f'K={k}: silhueta {linhas[-1]["silhueta"]:.3f}, estabilidade {media:.3f}, menor grupo {n.min()}')
    return pd.DataFrame(linhas)


def base():
    a, _ = E.treinos(E.uso(E.onboarding(E.coorte())))
    s = E.ler('assinaturas.csv')
    fim = pd.to_datetime(s.set_index('user_id').data_fim, errors='coerce')
    a['saiu_setembro'] = a.user_id.map(fim).between(E.OBS, pd.Timestamp('2026-09-30 23:59:59'))
    a['renovacao_desligada'] = renovacao_desligada(E.ler('eventos_assinatura.csv'), a.user_id)
    print('saídas em setembro:', int(a.saiu_setembro.sum()), '| renovação desligada antes de 01/09:',
          int(a.renovacao_desligada.sum()), '| saídas com renovação desligada:',
          int((a.saiu_setembro & a.renovacao_desligada).sum()))
    return a


def segmentar(a):
    t = a[a.treinos_validos.gt(0)].copy()
    print('treinaram em julho e agosto:', len(t), '| sem treino:', len(a) - len(t))
    esc = StandardScaler()
    Z = esc.fit_transform(medidas(t))
    tabela_k = escolher_k(Z)
    km = ajustar(Z, K)
    t['rotulo'] = km.labels_
    p = t.groupby('rotulo').agg(pct_ate_90d=('tempo_assinatura_dias', lambda s: (s <= 90).mean()),
                                ar_livre=('fracao_ar_livre_validos', 'median'), treinos=('treinos_validos', 'median'))
    nomes = nomear(p)
    a['grupo'] = a.user_id.map(t.set_index('user_id').rotulo.map(nomes)).fillna(SEM_TREINO)
    a['grupo'] = pd.Categorical(a.grupo, ORDEM, ordered=True)
    centros = pd.DataFrame(esc.inverse_transform(km.cluster_centers_), columns=['raiz_treinos', 'fracao_ar_livre', 'log_tempo'])
    centros['grupo'] = [nomes[i] for i in range(K)]
    centros['treinos'] = centros.raiz_treinos ** 2
    centros['tempo_dias'] = np.expm1(centros.log_tempo)
    sens = sensibilidade(t, Z, km.labels_)
    return a, tabela_k, centros, sens


def sensibilidade(t, Z, rotulos):
    """O resultado muda se a tendência entre julho e agosto entrar como quarta medida?"""
    m = t.tendencia_comparavel.notna().to_numpy()
    Z4 = np.column_stack([Z[m], StandardScaler().fit_transform(t.loc[m, ['tendencia_comparavel']].astype(float))])
    r4 = ajustar(Z4, K).labels_
    linhas = [{'teste': 'com tendência (4 medidas)', 'n': int(m.sum()), 'ari_com_resultado': adjusted_rand_score(rotulos[m], r4)}]
    for s in (1, 2, 3):
        linhas.append({'teste': f'outra semente ({s})', 'n': len(Z), 'ari_com_resultado': adjusted_rand_score(rotulos, ajustar(Z, K, s).labels_)})
    return pd.DataFrame(linhas)


def comparar_etapa1(a):
    """Onde caem, nos grupos novos, os assinantes de cada cluster da etapa 1."""
    sys.path.insert(0, str(ROOT / 'src/etapa2'))
    import kmeans_reproducao as R
    v = R.kmeans(R.treinos_validos(R.uso_bi(R.coorte())))[['user_id', 'cluster_nome']]
    c = a[['user_id', 'grupo']].merge(v, on='user_id', how='left', validate='one_to_one')
    assert c.cluster_nome.notna().all()
    print('ARI com a etapa 1:', round(adjusted_rand_score(c.cluster_nome, c.grupo.astype(str)), 3))
    x = pd.crosstab(c.cluster_nome, c.grupo)
    return x, adjusted_rand_score(c.cluster_nome, c.grupo.astype(str))


def perfil_grupos(a):
    g = a.groupby('grupo', observed=True)
    p = g.agg(n=('user_id', 'size'), treinos_mediana=('treinos_validos', 'median'),
              fracao_ar_livre_mediana=('fracao_ar_livre_validos', 'median'),
              tempo_dias_mediana=('tempo_assinatura_dias', 'median'),
              meta_dias_mediana=('dias_pretendidos', 'median'), idade_mediana=('idade', 'median'))
    p['pct_base'] = 100 * p.n / len(a)
    pct = lambda c, v: g[c].apply(lambda s: 100 * s.eq(v).mean())
    p['pct_anual'] = pct('plano_historico', 'anual')
    p['pct_ate_90d'] = g.tempo_assinatura_dias.apply(lambda s: 100 * s.le(90).mean())
    p['pct_com_relogio'] = g.relogio_conectado.apply(lambda s: 100 * s.ne('nenhum').mean())
    return p.reset_index()


def descritores(a):
    partes = []
    for c in ['plano_historico', 'tema_objetivo', 'faixa_idade', 'sexo', 'regiao', 'canal_aquisicao', 'relogio_conectado', 'nivel', 'dias_pretendidos']:
        x = a.assign(cat=a[c].astype('string').fillna('não informado'))
        t = x.groupby(['grupo', 'cat'], observed=True).size().rename('n').reset_index()
        t['pct'] = 100 * t.n / t.groupby('grupo', observed=True).n.transform('sum')
        partes.append(t.assign(dimensao=c).rename(columns={'cat': 'categoria'}))
    return pd.concat(partes, ignore_index=True)[['dimensao', 'grupo', 'categoria', 'n', 'pct']]


def saida(a):
    x = a.assign(renovacao=np.where(a.renovacao_desligada, 'desligada antes de 01/09', 'ligada em 01/09'))
    linhas = []
    for (g, r), s in x.groupby(['grupo', 'renovacao'], observed=True):
        linhas.append({'grupo': g, 'renovacao': r, 'n': len(s), 'saidas': int(s.saiu_setembro.sum())})
    for g, s in x.groupby('grupo', observed=True):
        linhas.append({'grupo': g, 'renovacao': 'todos', 'n': len(s), 'saidas': int(s.saiu_setembro.sum())})
    r = pd.DataFrame(linhas)
    r['pct_saida'] = 100 * r.saidas / r.n
    return r


AZUL, LARANJA, VERDE, AMARELO, CINZA, TEXTO, SUAVE = '#257de0', '#f47230', '#00b894', '#f2a600', '#9c9c9c', '#191919', '#666666'
CORES = dict(zip(ORDEM, [AZUL, LARANJA, VERDE, AMARELO, CINZA]))


def graficos(a, tabela_k, perf, sai, comp):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'text.color': TEXTO, 'axes.labelcolor': SUAVE, 'xtick.color': SUAVE,
                         'ytick.color': TEXTO, 'axes.edgecolor': '#d0d0d0', 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.titlelocation': 'left', 'axes.titlesize': 11,
                         'axes.titleweight': 'bold'})
    br = lambda v, d=0: f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

    def salvar(fig, nome, titulo, nota):
        fig.suptitle(titulo, x=.02, ha='left', fontsize=13, fontweight='bold')
        fig.text(.02, .012, nota, fontsize=8, color=SUAVE)
        fig.tight_layout(rect=(0, .045, 1, .97))
        fig.savefig(OUT / nome, dpi=150, facecolor='white')
        plt.close(fig)

    def limpar(ax):
        ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.tick_params(axis='y', length=0); ax.margins(x=.18)

    # 1. escolha do K
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6))
    for ax, (c, t, f) in zip(axs, [('silhueta', 'Silhueta (maior é melhor)', lambda v: br(v, 3)),
                                   ('estabilidade_minima', 'Estabilidade mínima (ARI)', lambda v: br(v, 2)),
                                   ('menor_grupo_pct', 'Menor grupo (% de quem treinou)', lambda v: br(v, 1) + '%')]):
        cores = [AZUL if k == K else '#bcd6f5' for k in tabela_k.k]
        b = ax.bar(tabela_k.k.astype(str), tabela_k[c], color=cores, width=.62)
        ax.bar_label(b, [f(v) for v in tabela_k[c]], padding=2, color=SUAVE, fontsize=8)
        ax.set_title(t); ax.set_xlabel('K'); ax.yaxis.set_visible(False); ax.spines['left'].set_visible(False)
    salvar(fig, 'escolha_k.png', f'K = {K} tem a maior silhueta, é estável e não cria grupo pequeno',
           f'K-Means em {br(int((a.treinos_validos > 0).sum()))} assinantes que treinaram em julho e agosto; estabilidade em 10 reamostragens de 80%')

    # 2. perfil dos grupos
    p = perf.set_index('grupo').loc[ORDEM[::-1]]
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.9), sharey=True)
    for ax, (c, t, f) in zip(axs, [('pct_base', 'Assinantes (% da base)', lambda v: br(v, 1) + '%'),
                                   ('treinos_mediana', 'Treinos em 2 meses', lambda v: br(v)),
                                   ('fracao_ar_livre_mediana', 'Treinos ao ar livre', lambda v: br(100 * v) + '%'),
                                   ('tempo_dias_mediana', 'Tempo de assinatura (dias)', lambda v: br(v))]):
        v = p[c].fillna(0)
        b = ax.barh(p.index, v, color=[CORES[g] for g in p.index], height=.62)
        ax.bar_label(b, ['—' if pd.isna(x) else f(x) for x in p[c]], padding=3, color=SUAVE, fontsize=9)
        ax.set_title(t); limpar(ax)
    salvar(fig, 'grupos.png', 'Cinco grupos: quanto treinam, onde treinam e há quanto tempo assinam',
           'Medianas por grupo. Base: 14.319 assinantes pagantes em 01/09/2026; treinos de julho e agosto')

    # 3. mapa
    t = a[a.treinos_validos.gt(0)].sample(4000, random_state=0)
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    for g in ['Novos'] + ORDEM[:3]:  # Novos por baixo, para não esconder os demais
        s = t[t.grupo.eq(g)]
        ax.scatter(s.treinos_validos.clip(upper=80), s.fracao_ar_livre_validos, s=9, color=CORES[g], alpha=.55, linewidths=0, label=g)
    ax.set_xlabel('treinos em julho e agosto (limitado a 80)'); ax.set_ylabel('parcela ao ar livre'); ax.tick_params(axis='y', colors=SUAVE)
    ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(1, 1), ncol=4, fontsize=8.5, markerscale=2)
    salvar(fig, 'mapa_grupos.png', 'A parcela ao ar livre separa quem treina fora de quem treina em ambiente fechado',
           'Amostra de 4.000 assinantes que treinaram. Os Novos ficam por baixo dos demais: o que os separa é o tempo de assinatura, que não aparece aqui')

    # 4. saída de setembro
    s = sai[sai.renovacao.ne('todos')].pivot(index='grupo', columns='renovacao', values='pct_saida').loc[ORDEM]
    n = sai[sai.renovacao.ne('todos')].pivot(index='grupo', columns='renovacao', values='n').loc[ORDEM]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    y = np.arange(len(ORDEM))
    for i, (col, cor, rot) in enumerate([('ligada em 01/09', AZUL, 'Renovação ligada'), ('desligada antes de 01/09', LARANJA, 'Renovação já desligada')]):
        b = ax.barh(y + (i - .5) * .36, s[col], height=.33, color=cor, label=rot)
        ax.bar_label(b, [f'{br(v, 1)}%  (n={br(m)})' for v, m in zip(s[col], n[col])], padding=3, color=SUAVE, fontsize=8.5)
    ax.set_yticks(y, ORDEM); ax.invert_yaxis(); limpar(ax)
    ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(1, 1), ncol=2, fontsize=9)
    salvar(fig, 'saida_setembro.png', 'A saída de setembro se concentra em quem já tinha desligado a renovação',
           '% que saiu entre 01/09 e 30/09, cruzado só depois de formar os grupos')

    # 5. comparação com a etapa 1
    c = comp.div(comp.sum(axis=1), axis=0) * 100
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.imshow(c.values, cmap='Blues', vmin=0, vmax=100)
    ax.set_xticks(range(c.shape[1]), c.columns, rotation=25, ha='right'); ax.set_yticks(range(c.shape[0]), c.index); ax.tick_params(length=0)
    for i in range(c.shape[0]):
        for j in range(c.shape[1]):
            ax.text(j, i, br(c.iloc[i, j]) + '%', ha='center', va='center', fontsize=8.5, color='white' if c.iloc[i, j] > 55 else TEXTO)
    ax.set_ylabel('cluster da etapa 1')
    salvar(fig, 'comparacao_etapa1.png', 'Os grupos novos reorganizam os clusters da etapa 1',
           'Cada linha soma 100%: para onde foram os assinantes de cada cluster da etapa 1')


def executar():
    OUT.mkdir(parents=True, exist_ok=True)
    PROC.mkdir(parents=True, exist_ok=True)
    a = base()
    if len(a) != 14319:
        raise ValueError(f'Coorte divergente: {len(a)}')
    a, tabela_k, centros, sens = segmentar(a)
    comp, ari = comparar_etapa1(a)
    sens = pd.concat([sens, pd.DataFrame([{'teste': 'clusters da etapa 1', 'n': len(a), 'ari_com_resultado': ari}])], ignore_index=True)
    perf, sai = perfil_grupos(a), saida(a)
    tabela_k.to_csv(OUT / 'escolha_k.csv', index=False)
    centros.to_csv(OUT / 'centros.csv', index=False)
    sens.to_csv(OUT / 'sensibilidade.csv', index=False)
    perf.to_csv(OUT / 'perfil_grupos.csv', index=False)
    descritores(a).to_csv(OUT / 'descritores_grupos.csv', index=False)
    sai.to_csv(OUT / 'saida_setembro.csv', index=False)
    comp.to_csv(OUT / 'comparacao_etapa1.csv')
    graficos(a, tabela_k, perf, sai, comp)
    a[['user_id', 'grupo', 'saiu_setembro', 'renovacao_desligada'] + MEDIDAS].to_csv(PROC / 'grupos_assinantes.csv', index=False)
    print(perf[['grupo', 'n', 'pct_base']].to_string(index=False))
    print('assinantes com grupo:', len(a), 'esperado: 14319')


if __name__ == '__main__':
    executar()
