"""Diagnóstico · por que o churn mensal subiu de 5,6% (2025) para 6,6% (jan-set 2026)?

Compara cada mês de 2026 com o mesmo mês de 2025 (jan a set), separando a base em quatro grupos:
mensal no Android, mensal no iOS, anual no mês do aniversário e anual fora dele. A diferença de churn
de cada mês se divide em duas partes:
- composição: a base mudou de formato (peso de cada grupo), com a taxa de 2025;
- taxa: o mesmo grupo saiu mais ou menos, com o peso de 2026.
Cada parte é atribuída a uma causa pelo mês e pelo grupo em que aparece (tabela CAUSAS abaixo). A falha de
GPS no Android é medida como a distância entre a saída do mensal Android e a do mensal iOS no mesmo mês;
o resto do aumento do mensal de março a julho fica com a mudança de preço (R$ 34,90 → R$ 39,90 em 01/03).

São associações no tempo, não prova de causa. Os testes de apoio (pagamentos, chamados, treinos,
pesquisa de saída) estão em evidencias.csv.

Entrada: dados/processados/diagnostico/painel_mensal.parquet (rodar painel_churn.py antes) e, para as
evidências, os arquivos de dados/brutos/ citados em cada bloco.
Saídas: saidas/diagnostico/*.csv e *.png.
Execução: python src/diagnostico/causas_churn.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'dados/brutos'
OUT = ROOT / 'saidas/diagnostico'
AZUL, LARANJA, CINZA, VERDE, TEXTO, SUAVE = '#257de0', '#f47230', '#9c9c9c', '#2e8b57', '#191919', '#666666'
plt.rcParams.update({'font.size': 10, 'text.color': TEXTO, 'axes.labelcolor': SUAVE, 'xtick.color': SUAVE,
                     'ytick.color': SUAVE, 'axes.edgecolor': '#d0d0d0', 'axes.spines.top': False,
                     'axes.spines.right': False})


def br(v, d=1):
    return f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def grupo(s):
    g = pd.Series('anual fora do aniversário', index=s.index)
    g[s.aniversario] = 'anual no aniversário'
    g[(s.plano_atual == 'mensal') & (s.sistema == 'android')] = 'mensal Android'
    g[(s.plano_atual == 'mensal') & (s.sistema != 'android')] = 'mensal iOS'
    return g


# ------------------------------------------------------------------ decomposição
def decompor(s):
    s = s.assign(grupo=grupo(s), ano=s.mes.str[:4], mm=s.mes.str[5:])
    s = s[s.mm <= '09']
    t = s.groupby(['ano', 'mm', 'grupo']).agg(n=('perda', 'size'), perdas=('perda', 'sum')).reset_index()
    t['taxa'] = t.perdas / t.n
    t['peso'] = t.n / t.groupby(['ano', 'mm']).n.transform('sum')
    w = t.pivot_table(index=['mm', 'grupo'], columns='ano', values=['peso', 'taxa', 'n']).fillna(0)
    w.columns = [f'{a}_{b}' for a, b in w.columns]
    w = w.reset_index()
    w['composicao'] = (w.peso_2026 - w.peso_2025) * w.taxa_2025
    w['taxa_efeito'] = w.peso_2026 * (w.taxa_2026 - w.taxa_2025)
    # falha de GPS: distância Android × iOS no mensal, nos meses do problema e no seguinte
    ios = w[w.grupo == 'mensal iOS'].set_index('mm').taxa_2026
    w['gps'] = 0.0
    m = (w.grupo == 'mensal Android') & w.mm.isin(['06', '07'])
    w.loc[m, 'gps'] = w[m].peso_2026 * (w[m].taxa_2026 - w[m].mm.map(ios)).clip(lower=0)
    w['taxa_efeito'] -= w.gps

    linhas = []
    for r in w.itertuples():
        mensal = r.grupo.startswith('mensal')
        if r.grupo == 'anual no aniversário':
            causa_c = 'Mais anuais chegando ao aniversário'
        else:
            causa_c = 'Base com menos mensais'
        if mensal and '03' <= r.mm <= '07':
            causa_t = 'Mudança de preço do mensal (01/03)'
        elif mensal and r.mm >= '08':
            causa_t = 'Agosto e setembro: quem sairia já tinha saído'
        elif mensal:
            causa_t = 'Janeiro e fevereiro (mensal)'
        else:
            causa_t = 'Renovação do anual no aniversário'
        linhas += [(r.mm, r.grupo, causa_c, r.composicao, r.composicao * r.n_2026 / r.peso_2026 if r.peso_2026 else 0),
                   (r.mm, r.grupo, causa_t, r.taxa_efeito, r.taxa_efeito * r.n_2026 / r.peso_2026 if r.peso_2026 else 0),
                   (r.mm, r.grupo, 'Falha de GPS no Android (mai-jun)', r.gps,
                    r.gps * r.n_2026 / r.peso_2026 if r.peso_2026 else 0)]
    d = pd.DataFrame(linhas, columns=['mes', 'grupo', 'causa', 'pp', 'perdas'])
    d = d[d.pp.abs() > 0]
    base = s.groupby(['ano', 'mm']).perda.mean().unstack(0).mean()
    resumo = d.groupby('causa').agg(pp=('pp', 'sum'), perdas=('perdas', 'sum'))
    resumo['pp'] = 100 * resumo.pp / 9
    resumo = resumo.sort_values('pp', ascending=False).reset_index()
    resumo['perdas'] = resumo.perdas.round().astype(int)
    print(f'churn médio jan-set: 2025 {100 * base["2025"]:.2f}% · 2026 {100 * base["2026"]:.2f}% '
          f'· diferença {100 * (base["2026"] - base["2025"]):.2f} pp')
    print(resumo.to_string(index=False))
    print(f'soma das causas: {resumo.pp.sum():.2f} pp (confere com a diferença)')
    return resumo, base, w


# ------------------------------------------------------------------ evidências
def evidencias(s):
    ev = []
    # 1. saída por falha de pagamento (motivo do fim em assinaturas.csv)
    p = s[s.perda == 1].assign(ano=s.mes.str[:4])
    inv = p.groupby('ano').motivo_fim.apply(lambda x: (x == 'falha_pagamento').mean())
    ev.append(('Falha de pagamento', 'Parte das saídas com motivo falha_pagamento',
               f'2025: {br(100 * inv["2025"])}% · 2026: {br(100 * inv["2026"])}%', 'assinaturas.csv (motivo_fim)'))
    # 2. preço cobrado do mensal
    pg = pd.read_csv(RAW / 'pagamentos.csv', dtype=str, keep_default_na=False, usecols=['data_hora', 'valor', 'status'])
    print(f'pagamentos.csv: {len(pg):,} linhas')
    pg = pg[pg.status == 'aprovado']
    pg['v'] = pd.to_numeric(pg.valor.str.replace('R$ ', '', regex=False).str.replace(',', '.'), errors='coerce')
    pg['m'] = pg.data_hora.str[:7]
    for m in ['2026-02', '2026-03']:
        x = pg[(pg.m == m) & (pg.v < 100) & (pg.v > 30)].v.round(2).value_counts()
        ev.append(('Preço', f'Cobranças aprovadas do mensal em {m}',
                   ' · '.join(f'R$ {br(k, 2)}: {br(v, 0)}' for k, v in x.items()), 'pagamentos.csv'))
    # 3. GPS do Android
    at = pd.read_parquet(RAW / 'atividades.parquet', columns=['user_id', 'inicio', 'origem', 'gps_ok'])
    print(f'atividades.parquet: {len(at):,} linhas')
    u = pd.read_csv(RAW / 'usuarios.csv', dtype=str, keep_default_na=False, usecols=['user_id', 'sistema'])
    at = at[at.origem == 'app'].merge(u.assign(sistema=u.sistema.str.lower()), on='user_id', how='left')
    at['m'] = pd.to_datetime(at.inicio.astype(str).str[:10]).dt.strftime('%Y-%m')
    at['ok'] = at.gps_ok.astype(str).str.lower().isin(['true', '1', 'sim'])
    g = at.pivot_table(index='m', columns='sistema', values='ok', aggfunc='mean')
    g.to_csv(OUT / 'gps_ok_por_sistema.csv')
    ev.append(('GPS Android', 'Treinos no app com GPS registrado, Android',
               f'abr: {br(100 * g.loc["2026-04", "android"])}% · mai: {br(100 * g.loc["2026-05", "android"])}% · '
               f'jun: {br(100 * g.loc["2026-06", "android"])}% · jul: {br(100 * g.loc["2026-07", "android"])}% '
               f'(iOS: 100% em todos os meses)', 'atividades.parquet (origem app)'))
    t = pd.read_csv(RAW / 'tickets_suporte.csv', dtype=str, keep_default_na=False)
    print(f'tickets_suporte.csv: {len(t):,} linhas')
    t['m'] = t.aberto_em.str[:7]
    tec = t[t.categoria_atendente == 'tecnico']
    pm = tec.groupby('m').size()
    x = tec[tec.m.isin(['2026-05', '2026-06'])].merge(u, on='user_id', how='left')
    ev.append(('GPS Android', 'Chamados técnicos ao suporte por mês',
               f'média jul/25-abr/26: {pm.loc["2025-07":"2026-04"].mean():.0f} · mai/26: {pm["2026-05"]} · '
               f'jun/26: {pm["2026-06"]}', 'tickets_suporte.csv'))
    ev.append(('GPS Android', 'Chamados técnicos de mai-jun: Android e sem solução',
               f'{br(100 * (x.sistema.str.lower() == "android").mean())}% Android · '
               f'{br(100 * x.status.isin(["aberto", "sem_resposta"]).mean())}% abertos ou sem resposta',
               'tickets_suporte.csv × usuarios.csv'))
    pd.crosstab(t.m, t.categoria_atendente).to_csv(OUT / 'chamados_por_categoria.csv')
    # 4. pesquisa de saída: motivo marcado × o que o comentário diz
    q = pd.read_csv(RAW / 'pesquisa_saida.csv', dtype=str, keep_default_na=False)
    print(f'pesquisa_saida.csv: {len(q):,} linhas')
    temas = {'objetivo cumprido': r'prova|viagem|casamento|objetivo|consegui|era s[oó]|praia|festa|apresenta',
             'preço ou aumento': r'caro|aument|pre[cç]o|reajust|subiu|valor|dinheiro|grana|desconto',
             'problema técnico': r'gps|bug|trav|atualiza|grava',
             'enjoou ou parou de usar': r'enjoei|mesm[oa]|chat[oa]|vontade|tempo|n[aã]o (?:estou|t[oô]) usando|naoe'}
    c = q[q.comentario != ''].copy()
    for k, v in temas.items():
        c[k] = c.comentario.str.lower().str.contains(v)
    tab = c.groupby('motivo_principal')[list(temas)].mean().mul(100).round(1)
    tab.insert(0, 'respostas', q.motivo_principal.value_counts())
    tab.insert(1, 'com comentário', c.motivo_principal.value_counts())
    tab.to_csv(OUT / 'pesquisa_saida_temas.csv')
    print(tab.to_string())
    pr = tab.loc['preco']
    ev.append(('Pesquisa de saída', 'Quem marcou "preço" e deixou comentário',
               f'{int(pr["com comentário"])} de {int(pr.respostas)}: {br(pr["objetivo cumprido"])}% falam de objetivo '
               f'cumprido; {br(pr["preço ou aumento"])}% falam de preço', 'pesquisa_saida.csv (só site, desde 01/06)'))
    # 5. anual no aniversário
    an = s[s.aniversario].assign(ano=s.mes.str[:4], mm=s.mes.str[5:])
    an = an[an.mm <= '09'].groupby('ano').perda.mean()
    ev.append(('Anual', 'Não renovam no mês do aniversário (jan-set)',
               f'2025: {br(100 * an["2025"])}% · 2026: {br(100 * an["2026"])}%', 'painel_mensal'))
    ev = pd.DataFrame(ev, columns=['frente', 'medida', 'resultado', 'fonte'])
    ev.to_csv(OUT / 'evidencias.csv', index=False)
    return ev


# ------------------------------------------------------------------ gráficos
def graficos(s, resumo):
    s = s.assign(grupo=grupo(s))
    m = s[s.plano_atual == 'mensal'].pivot_table(index='mes', columns='sistema', values='perda', aggfunc='mean') * 100
    a = s[s.plano_atual == 'anual'].groupby('mes').perda.mean() * 100
    meses = list(m.index)
    x = range(len(meses))
    rot = [f'{k[5:]}/{k[2:4]}' for k in meses]

    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.axvspan(meses.index('2026-03') - .5, meses.index('2026-05') + .5, color=LARANJA, alpha=.08)
    ax.axvspan(meses.index('2026-06') - .5, meses.index('2026-07') + .5, color=AZUL, alpha=.08)
    ax.plot(x, m['ios'], color=CINZA, lw=2, label='Mensal, iOS')
    ax.plot(x, m['android'], color=AZUL, lw=2, label='Mensal, Android')
    ax.plot(x, a.values, color=VERDE, lw=2, ls='--', label='Anual (todos)')
    ax.text(meses.index('2026-03') - .4, 16.3, 'Preço do mensal\nR$ 34,90 → 39,90', color=LARANJA, fontsize=9, va='top')
    ax.text(meses.index('2026-06') - .4, 16.3, 'GPS do Android\nfalha (mai-jun)', color=AZUL, fontsize=9, va='top')
    ax.set_xticks(list(x), rot, fontsize=8)
    ax.set_ylim(0, 17)
    ax.set_ylabel('Saída no mês (%)')
    ax.yaxis.set_major_formatter(lambda v, _: br(v, 0) + '%')
    ax.legend(frameon=False, loc='upper left', fontsize=9)
    ax.set_title('Saída mensal por plano e sistema do celular', loc='left', fontweight='bold')
    fig.text(.01, .01, 'Perdas no mês ÷ pagantes ativos no início do mês. Fonte: painel_mensal (assinaturas, usuários).',
             fontsize=8, color=SUAVE)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(OUT / 'churn_por_plano_sistema.png', dpi=150, facecolor='white')
    plt.close(fig)

    r = resumo.sort_values('pp')
    fig, ax = plt.subplots(figsize=(10, 3.8))
    cor = [LARANJA if v > 0 else VERDE for v in r.pp]
    ax.barh(r.causa, r.pp, color=cor, height=.6)
    for i, (v, n) in enumerate(zip(r.pp, r.perdas)):
        ax.text(v + (.01 if v >= 0 else -.01), i, f'{"+" if v > 0 else ""}{br(v, 2)} pp ({"+" if n > 0 else ""}{br(n, 0)} saídas)',
                va='center', ha='left' if v >= 0 else 'right', fontsize=9)
    ax.axvline(0, color='#d0d0d0')
    lim = r.pp.abs().max() * 1.9
    ax.set_xlim(-lim, lim)
    ax.xaxis.set_major_formatter(lambda v, _: br(v, 2))
    ax.set_xlabel('Pontos percentuais do churn mensal médio (jan-set 2026 contra jan-set 2025)')
    ax.set_title(f'O que explica a alta de {br(resumo.pp.sum(), 2)} pp no churn mensal', loc='left', fontweight='bold')
    fig.tight_layout()
    fig.savefig(OUT / 'decomposicao_alta_churn.png', dpi=150, facecolor='white')
    plt.close(fig)
    print('Gerados: churn_por_plano_sistema.png, decomposicao_alta_churn.png')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    s = pd.read_parquet(ROOT / 'dados/processados/diagnostico/painel_mensal.parquet')
    print(f'painel: {len(s):,} linhas')
    resumo, base, w = decompor(s)
    resumo.to_csv(OUT / 'decomposicao_alta_churn.csv', index=False)
    w.to_csv(OUT / 'decomposicao_por_mes_grupo.csv', index=False)
    s.assign(grupo=grupo(s)).pivot_table(index='mes', columns='grupo', values='perda', aggfunc='mean') \
        .mul(100).round(2).to_csv(OUT / 'churn_por_grupo.csv')
    ev = evidencias(s)
    print(ev.to_string(index=False))
    graficos(s, resumo)
