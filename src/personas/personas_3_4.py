"""Item 3.4: personas a partir dos cinco grupos aprovados no item 3.3.

Para cada grupo: tamanho, valor (receita mensal estimada pelo último pagamento aprovado), saída de setembro
(total e entre quem tinha renovação no mês), motivo da saída, perfil e próximas renovações do plano anual.
Lê os grupos de dados/processados/segmentacao/grupos_assinantes.csv: rodar antes src/segmentacao/kmeans_3_3.py.
Executar da raiz: python src/personas/personas_3_4.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/eda'))
sys.path.insert(0, str(ROOT / 'src/etapa1'))
sys.path.insert(0, str(ROOT / 'src/segmentacao'))
import eda_perfil_assinantes as E
from regras import marcar_pagamentos_duplicados
from kmeans_3_3 import ORDEM, CORES, renovacao_desligada

OUT = ROOT / 'saidas/personas'
GRUPOS = ROOT / 'dados/processados/segmentacao/grupos_assinantes.csv'
CORTE = pd.Timestamp('2026-10-01')   # eventos até 30/09, a data de corte do case
MESES = {10: 'outubro', 11: 'novembro', 12: 'dezembro'}


def wilson(saidas, n, z=1.96):
    """Intervalo de confiança de 95% de uma proporção, em %."""
    saidas, n = np.asarray(saidas, float), np.asarray(n, float)
    p = saidas / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margem = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (centro - margem), 100 * (centro + margem)


def situacao_setembro(plano, inicio):
    """Quem tinha renovação em setembro: todo mensal e o anual que fez aniversário do plano em setembro."""
    aniversario = plano.eq('anual') & inicio.dt.month.eq(9) & inicio.lt('2026-01-01')
    return pd.Series(np.select([plano.eq('mensal'), aniversario], ['mensal', 'anual no aniversário'], 'anual fora do aniversário'), index=plano.index)


def motivo_saida(eventos):
    """Motivo pelo último evento de encerramento em setembro: falha de cobrança ou decisão do assinante."""
    fim = eventos[eventos.evento.isin(['assinatura_expirada', 'cancelamento_web', 'chargeback', 'reembolso'])]
    fim = fim.sort_values('dt', kind='stable').groupby('user_id').agg(evento=('evento', 'last'), detalhe=('detalhe', 'last'))
    involuntaria = fim.detalhe.isin(['falha_pagamento', 'chargeback']) | fim.evento.eq('chargeback')
    return pd.Series(np.where(involuntaria, 'falha de pagamento', 'decisão do assinante'), index=fim.index)


def valor_mensal(pagamentos, ids, plano):
    """Último pagamento aprovado antes de 01/09, sem cópias duplicadas; o anual é dividido por 12."""
    p = pagamentos.copy()
    p['data_local'] = E.local(p.data_hora)
    p['centavos'] = pd.to_numeric(p.valor.str.replace('R$', '', regex=False).str.replace(' ', '', regex=False)
                                  .str.replace(',', '.', regex=False), errors='coerce').mul(100).round().astype('Int64')
    ap = p[p.status.eq('aprovado')].copy()
    ap = ap[~marcar_pagamentos_duplicados(ap, valor_col='centavos') & ap.data_local.lt(E.OBS)]
    ultimo = ap.sort_values('data_local', kind='stable').groupby('user_id').centavos.last() / 100
    v = pd.Series(ids).map(ultimo).astype(float).to_numpy()
    return np.where(np.asarray(plano) == 'anual', v / 12, v), v


def base():
    a, _ = E.treinos(E.uso(E.onboarding(E.coorte())))
    g = pd.read_csv(GRUPOS)
    n = len(a)
    a = a.merge(g[['user_id', 'grupo', 'saiu_setembro', 'renovacao_desligada']], on='user_id', how='left', validate='one_to_one')
    assert len(a) == n == 14319 and a.grupo.notna().all(), 'Grupos do item 3.3 ausentes ou divergentes'
    a['grupo'] = pd.Categorical(a.grupo, ORDEM, ordered=True)
    s = E.ler('assinaturas.csv').set_index('user_id')
    a['inicio'] = pd.to_datetime(a.user_id.map(s.inicio))
    a['situacao'] = situacao_setembro(a.plano_historico, a.inicio)
    e = E.ler('eventos_assinatura.csv')
    e['dt'] = E.local(e.data_hora)
    set_ = e[e.user_id.isin(set(a.user_id[a.saiu_setembro])) & e.dt.ge(E.OBS) & e.dt.lt(CORTE)]
    a['motivo'] = a.user_id.map(motivo_saida(set_))
    assert a.loc[a.saiu_setembro, 'motivo'].notna().all(), 'Saída sem evento de encerramento em setembro'
    a['renovacao_desligada_3009'] = renovacao_desligada(e.drop(columns='dt'), a.user_id, CORTE)
    a['valor_mensal'], a['ultimo_pagamento'] = valor_mensal(E.ler('pagamentos.csv'), a.user_id, a.plano_historico)
    assert a.valor_mensal.notna().all(), 'Assinante sem pagamento aprovado antes de 01/09'
    print('saídas:', int(a.saiu_setembro.sum()), '| por motivo:', a.motivo.value_counts().to_dict())
    return a


def personas(a):
    g = a.groupby('grupo', observed=True)
    p = g.agg(n=('user_id', 'size'), saidas=('saiu_setembro', 'sum'), receita_mensal=('valor_mensal', 'sum'),
              treinos_mediana=('treinos_validos', 'median'), fracao_ar_livre_mediana=('fracao_ar_livre_validos', 'median'),
              tempo_dias_mediana=('tempo_assinatura_dias', 'median'), meta_dias_mediana=('dias_pretendidos', 'median'),
              idade_mediana=('idade', 'median'))
    p['pct_base'] = 100 * p.n / len(a)
    p['pct_receita'] = 100 * p.receita_mensal / a.valor_mensal.sum()
    p['valor_mensal_medio'] = p.receita_mensal / p.n
    p['pct_saida'] = 100 * p.saidas / p.n
    p['ic95_inf'], p['ic95_sup'] = wilson(p.saidas, p.n)
    p['pct_das_saidas'] = 100 * p.saidas / a.saiu_setembro.sum()
    ex = a[a.situacao.ne('anual fora do aniversário')].groupby('grupo', observed=True)
    p['n_com_renovacao_set'] = ex.size()
    p['saidas_com_renovacao_set'] = ex.saiu_setembro.sum()
    p['pct_saida_com_renovacao_set'] = 100 * p.saidas_com_renovacao_set / p.n_com_renovacao_set
    p['ic95_renov_inf'], p['ic95_renov_sup'] = wilson(p.saidas_com_renovacao_set, p.n_com_renovacao_set)
    p['receita_anual_perdida_set'] = g.apply(lambda s: 12 * s.loc[s.saiu_setembro, 'valor_mensal'].sum())
    p['pct_anual'] = g.plano_historico.apply(lambda s: 100 * s.eq('anual').mean())
    p['pct_renovacao_desligada_0109'] = g.renovacao_desligada.apply(lambda s: 100 * s.mean())
    p['pct_saidas_falha_pagamento'] = g.apply(lambda s: 100 * s.motivo.eq('falha de pagamento').sum() / max(s.saiu_setembro.sum(), 1))
    p['pct_influenciador'] = g.canal_aquisicao.apply(lambda s: 100 * s.eq('influenciador').mean())
    util = a[a.tema_objetivo.ne('sem resposta útil')].groupby('grupo', observed=True).tema_objetivo
    p['tema_mais_citado'] = util.agg(lambda s: s.value_counts().index[0])
    p['pct_tema_mais_citado'] = util.agg(lambda s: 100 * s.value_counts(normalize=True).iloc[0])
    return p.reset_index()


def momento(a):
    t = a.groupby(['grupo', 'situacao'], observed=True).saiu_setembro.agg(n='size', saidas='sum').reset_index()
    t['pct_saida'] = 100 * t.saidas / t.n
    t['ic95_inf'], t['ic95_sup'] = wilson(t.saidas, t.n)
    return t


def motivos(a):
    t = a[a.saiu_setembro].groupby(['grupo', 'motivo'], observed=True).size().rename('saidas').reset_index()
    t['pct'] = 100 * t.saidas / t.groupby('grupo', observed=True).saidas.transform('sum')
    return t


def proximas_renovacoes(a):
    """Anuais que seguiam ativos em 30/09 e fazem aniversário do plano em outubro, novembro ou dezembro."""
    x = a[a.plano_historico.eq('anual') & ~a.saiu_setembro & a.inicio.lt('2026-01-01') & a.inicio.dt.month.isin(list(MESES))].copy()
    x['mes'] = pd.Categorical(x.inicio.dt.month.map(MESES), list(MESES.values()), ordered=True)
    t = x.groupby(['mes', 'grupo'], observed=True).agg(aniversariantes=('user_id', 'size'),
                                                         renovacao_ja_desligada_3009=('renovacao_desligada_3009', 'sum'),
                                                         receita_anual=('ultimo_pagamento', 'sum')).reset_index()
    return t


AZUL, LARANJA, TEXTO, SUAVE = '#257de0', '#f47230', '#191919', '#666666'


def graficos(a, p, mom, prox):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'text.color': TEXTO, 'axes.labelcolor': SUAVE, 'xtick.color': SUAVE,
                         'ytick.color': TEXTO, 'axes.edgecolor': '#d0d0d0', 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.titlelocation': 'left', 'axes.titlesize': 11, 'axes.titleweight': 'bold'})
    br = lambda v, d=0: f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

    def salvar(fig, nome, titulo, nota):
        fig.suptitle(titulo, x=.02, ha='left', fontsize=13, fontweight='bold')
        fig.text(.02, .012, nota, fontsize=8, color=SUAVE)
        fig.tight_layout(rect=(0, .045, 1, .97))
        fig.savefig(OUT / nome, dpi=150, facecolor='white')
        plt.close(fig)

    # 1. matriz valor x risco
    fig, ax = plt.subplots(figsize=(9, 5.6))
    for _, r in p.iterrows():
        ax.scatter(r.pct_saida_com_renovacao_set, r.receita_mensal / 1000, s=r.n / 6, color=CORES[r.grupo], alpha=.85, edgecolors='white', linewidths=2)
        ax.annotate(f'{r.grupo}\n{br(r.n)} assinantes · {br(r.pct_saida_com_renovacao_set, 1)}%', (r.pct_saida_com_renovacao_set, r.receita_mensal / 1000),
                    xytext=(np.sqrt(r.n / 6) / 2 + 6, 0), textcoords='offset points', ha='left', va='center', fontsize=8.5, color=TEXTO)
    xm = 100 * a[a.situacao.ne('anual fora do aniversário')].saiu_setembro.mean()
    ax.axvline(xm, color='#d0d0d0', lw=1, ls='--')
    ax.text(xm, .02, f' média: {br(xm, 1)}%', color=SUAVE, fontsize=8, va='bottom', transform=ax.get_xaxis_transform())
    ax.set_xlabel('% que saiu em setembro, entre quem tinha renovação no mês')
    ax.set_ylabel('receita mensal estimada (R$ mil)'); ax.tick_params(axis='y', colors=SUAVE)
    ax.set_xlim(0, 100); ax.margins(y=.2)
    salvar(fig, 'matriz_valor_risco.png', 'Valor e risco de cada persona',
           'Receita: último pagamento aprovado antes de 01/09 (anual ÷ 12). Risco: mensais e anuais no mês de aniversário do plano')

    # 2. saída por momento da renovação
    ordem = ['mensal', 'anual no aniversário', 'anual fora do aniversário']
    rot = {'mensal': 'Mensal', 'anual no aniversário': 'Anual, mês de aniversário', 'anual fora do aniversário': 'Anual, fora do aniversário'}
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.9), sharey=True)
    for ax, sit in zip(axs, ordem):
        m = mom[mom.situacao.eq(sit)].set_index('grupo').reindex(ORDEM[::-1])
        b = ax.barh(m.index, m.pct_saida.fillna(0), color=[CORES[g] for g in m.index], height=.62)
        ax.bar_label(b, ['—' if pd.isna(n) else f'{br(v, 1)}%  (de {br(n)})' for v, n in zip(m.pct_saida, m.n)], padding=3, color=SUAVE, fontsize=8.5)
        ax.set_title(rot[sit]); ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.tick_params(axis='y', length=0)
        ax.set_xlim(0, max(mom.pct_saida.max(), 1) * 1.45)
    salvar(fig, 'saida_por_momento.png', 'No plano anual, a saída acontece no mês de aniversário',
           '% que saiu em setembro. Base: 14.319 assinantes pagantes em 01/09/2026')

    # 3. próximas renovações
    t = prox.groupby('grupo', observed=True)[['aniversariantes', 'renovacao_ja_desligada_3009']].sum().reindex(ORDEM[::-1]).fillna(0)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    y = np.arange(len(t))
    b1 = ax.barh(y + .18, t.aniversariantes, height=.33, color=AZUL, label='Fazem aniversário do plano')
    b2 = ax.barh(y - .18, t.renovacao_ja_desligada_3009, height=.33, color=LARANJA, label='Já desligaram a renovação até 30/09')
    ax.bar_label(b1, [br(v) for v in t.aniversariantes], padding=3, color=SUAVE, fontsize=9)
    ax.bar_label(b2, [br(v) for v in t.renovacao_ja_desligada_3009], padding=3, color=SUAVE, fontsize=9)
    ax.set_yticks(y, t.index); ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.tick_params(axis='y', length=0); ax.margins(x=.15)
    ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(1, 1), ncol=2, fontsize=9)
    salvar(fig, 'proximas_renovacoes.png', 'Renovações do plano anual de outubro a dezembro',
           'Anuais ativos em 30/09 com aniversário do plano em outubro, novembro ou dezembro')


def executar():
    OUT.mkdir(parents=True, exist_ok=True)
    a = base()
    p, mom, prox = personas(a), momento(a), proximas_renovacoes(a)
    p.to_csv(OUT / 'personas.csv', index=False)
    mom.to_csv(OUT / 'saida_por_momento.csv', index=False)
    motivos(a).to_csv(OUT / 'motivo_saida.csv', index=False)
    prox.to_csv(OUT / 'proximas_renovacoes.csv', index=False)
    graficos(a, p, mom, prox)
    print(p[['grupo', 'n', 'pct_receita', 'pct_saida', 'pct_saida_com_renovacao_set']].round(1).to_string(index=False))
    print('receita mensal estimada:', round(a.valor_mensal.sum(), 2))


if __name__ == '__main__':
    executar()
