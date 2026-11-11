"""EDA · distribuições e correlação das sete variáveis do K-Means com o churn de setembro/2026.

Lê dados/processados/coorte_setembro_clusters.csv (gerado por src/etapa2/kmeans_reproducao.py).
Gera os gráficos em saidas/eda/ e o resumo saidas/eda/eda_correlacao.md, só com números agregados.
Execução: python src/eda/eda_correlacao.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'dados/processados/coorte_setembro_clusters.csv'
OUT = ROOT / 'saidas/eda'

# Paleta de referência validada (skill de dataviz): 5 primeiros slots categóricos, um por cluster;
# saiu em vermelho contra ficou em cinza; correlação em divergente azul <-> vermelho com meio cinza.
CLUSTER_COR = {0: '#2a78d6', 1: '#eb6834', 2: '#1baf7a', 3: '#eda100', 4: '#e87ba4'}
SAIU, FICOU = '#e34948', '#9a9893'
TXT, TXT2, GRADE, FUNDO = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
VARS = {
    'treinos_bi_2m': 'Treinos registrados (jul+ago)',
    'dias_ativos_2m': 'Dias ativos (jul+ago)',
    'sessoes_app_2m': 'Sessões no app (jul+ago)',
    'treinos_validos_2m': 'Treinos válidos detalhados (jul+ago)',
    'tempo_assinatura_dias': 'Tempo de assinatura (dias)',
    'tendencia_atividade': 'Tendência ago vs jul (−1 a +1)',
    'fracao_ar_livre': 'Fração dos treinos ao ar livre',
}
NOMES = {0: 'C0 Moderados guiados', 1: 'C1 Frequentes', 2: 'C2 Moderados ao ar livre', 3: 'C3 Pouco ativos', 4: 'C4 Novos em aceleração'}

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'text.color': TXT, 'axes.labelcolor': TXT2,
                     'axes.edgecolor': GRADE, 'xtick.color': TXT2, 'ytick.color': TXT2, 'axes.facecolor': FUNDO,
                     'figure.facecolor': FUNDO, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': GRADE, 'grid.linewidth': 0.6, 'axes.axisbelow': True,
                     'axes.formatter.use_locale': False})
VIRGULA = matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:g}'.replace('.', ','))


def pct(v, d=1):
    return f'{v:.{d}f}%'.replace('.', ',')


def num(v, d=0):
    return f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def salvar(fig, nome):
    # Vírgula decimal em todos os eixos numéricos (inclui a barra de cores).
    for ax in fig.axes:
        for eixo in (ax.xaxis, ax.yaxis):
            if isinstance(eixo.get_major_formatter(), matplotlib.ticker.ScalarFormatter):
                eixo.set_major_formatter(VIRGULA)
    fig.savefig(OUT / nome, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print('gráfico', nome)


def faixas(s):
    """Faixas para a taxa de churn: quintis quando a variável tem valores suficientes; senão, valores únicos agrupados."""
    if s.name == 'fracao_ar_livre':
        return pd.cut(s, [-0.01, 0, 0.25, 0.5, 0.75, 0.99, 1.0], labels=['0', '0–25%', '25–50%', '50–75%', '75–99%', '100%'])
    if s.name == 'tendencia_atividade':
        return pd.cut(s, [-1.01, -0.3, -0.05, 0.05, 0.3, 1.0], labels=['queda forte', 'queda', 'estável', 'alta', 'alta forte'])
    q = pd.qcut(s.rank(method='first'), 5, labels=False)
    lim = s.groupby(q).agg(['min', 'max'])
    rot = [f'{num(a)}–{num(b)}' for a, b in lim.itertuples(index=False)]
    # Categoria ordenada pelo quintil, para o eixo seguir a ordem dos valores e não a alfabética.
    return pd.Categorical(q.map(dict(enumerate(rot))), categories=rot, ordered=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(BASE)
    y = df.churn_setembro
    base_churn = y.mean() * 100
    print(f'base: {len(df):,} assinantes, churn {base_churn:.2f}%')
    linhas = []

    # 1. Distribuições: histograma de cada variável, com média e mediana.
    fig, axs = plt.subplots(2, 4, figsize=(14, 6.2))
    for ax, (c, rot) in zip(axs.flat, VARS.items()):
        s = df[c]
        ax.hist(s.clip(upper=s.quantile(0.995)), bins=40, color='#2a78d6', edgecolor=FUNDO, linewidth=0.4)
        ax.axvline(s.median(), color=TXT, linewidth=1.2, label='mediana')
        ax.axvline(s.mean(), color=TXT2, linewidth=1.2, linestyle='--', label='média')
        ax.set_title(rot, fontsize=9, loc='left', color=TXT)
        ax.set_ylabel('assinantes')
    axs.flat[-1].axis('off')
    axs.flat[0].legend(frameon=False, fontsize=8)
    fig.suptitle('Como cada variável se distribui na coorte de 01/09/2026 (14.319 assinantes; cauda acima do p99,5 cortada)', x=0.01, ha='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '01_distribuicoes_variaveis.png')

    # 2. Boxplots saiu x ficou.
    fig, axs = plt.subplots(2, 4, figsize=(14, 6.2))
    for ax, (c, rot) in zip(axs.flat, VARS.items()):
        dados = [df.loc[y == 0, c], df.loc[y == 1, c]]
        bp = ax.boxplot(dados, tick_labels=['ficou', 'saiu'], showfliers=False, patch_artist=True, widths=0.5,
                        medianprops={'color': TXT, 'linewidth': 1.4}, whiskerprops={'color': TXT2}, capprops={'color': TXT2})
        for patch, cor in zip(bp['boxes'], [FICOU, SAIU]):
            patch.set(facecolor=cor, edgecolor=cor, alpha=0.85)
        for i, d in enumerate(dados, start=1):
            ax.annotate(num(d.median(), 2 if d.median() < 1 else 0), (i + 0.28, d.median()), fontsize=8, color=TXT, va='center')
        ax.set_title(rot, fontsize=9, loc='left', color=TXT)
    axs.flat[-1].axis('off')
    fig.suptitle(f'Quem saiu em setembro se comportava diferente em julho e agosto? (ficou: {num((y == 0).sum())} · saiu: {num(y.sum())}; sem pontos extremos)',
                 x=0.01, ha='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '02_boxplot_saiu_ficou.png')

    # 3. Churn por faixa de cada variável, contra a média da base.
    fig, axs = plt.subplots(2, 4, figsize=(15, 6.6))
    for ax, (c, rot) in zip(axs.flat, VARS.items()):
        f = faixas(df[c])
        t = df.groupby(f, observed=True).churn_setembro.agg(['mean', 'size'])
        ax.bar(range(len(t)), t['mean'] * 100, color='#2a78d6', width=0.7)
        ax.axhline(base_churn, color=TXT, linestyle='--', linewidth=1)
        for i, (m, n) in enumerate(zip(t['mean'], t['size'])):
            ax.annotate(pct(m * 100), (i, m * 100), ha='center', va='bottom', fontsize=7.5, color=TXT, xytext=(0, 2), textcoords='offset points')
        ax.set_xticks(range(len(t)), [str(i) for i in t.index], rotation=30, ha='right', fontsize=7.5)
        ax.set_title(rot, fontsize=9, loc='left', color=TXT)
        ax.set_ylabel('churn em setembro (%)')
        ax.set_ylim(0, max(t['mean'].max() * 100 * 1.25, base_churn * 1.5))
        for nome_faixa, (m, n) in zip(t.index, t.itertuples(index=False)):
            linhas.append((rot, str(nome_faixa), n, m * 100))
    axs.flat[-1].axis('off')
    axs.flat[-1].text(0, 0.6, f'Linha tracejada: churn da base\n({pct(base_churn, 2)} em setembro).\n\nFaixas por quintil; ar livre e\ntendência em faixas fixas.',
                      fontsize=9, color=TXT2, transform=axs.flat[-1].transAxes)
    fig.suptitle('Em que faixa de cada variável o churn de setembro se concentra?', x=0.01, ha='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '03_churn_por_faixa.png')

    # 4. Correlação de Spearman entre as variáveis e com a saída.
    cols = list(VARS) + ['churn_setembro']
    rho = df[cols].corr(method='spearman')
    curto = {**{c: c.replace('_2m', '').replace('_', ' ') for c in VARS}, 'churn_setembro': 'churn setembro'}
    fig, ax = plt.subplots(figsize=(8.2, 7))
    im = ax.imshow(rho, cmap=matplotlib.colors.LinearSegmentedColormap.from_list('div', ['#2a78d6', '#f0efec', '#e34948']), vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), [curto[c] for c in cols], rotation=40, ha='right')
    ax.set_yticks(range(len(cols)), [curto[c] for c in cols])
    ax.grid(False)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, num(rho.iloc[i, j], 2), ha='center', va='center', fontsize=8, color=TXT)
    fig.colorbar(im, ax=ax, shrink=0.75, label='correlação de Spearman')
    ax.set_title('Quais variáveis andam juntas e quais acompanham a saída?', loc='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '04_correlacao_spearman.png')

    # 5. Força de cada variável para separar quem saiu (AUC univariada) e correlação com a saída.
    sep = []
    for c, rot in VARS.items():
        auc = roc_auc_score(y, df[c])
        r, p = spearmanr(df[c], y)
        sep.append((rot, max(auc, 1 - auc), 'menor' if auc < 0.5 else 'maior', r, p))
    sep.sort(key=lambda x: -x[1])
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.barh(range(len(sep)), [s[1] for s in sep], color='#2a78d6', height=0.6)
    ax.axvline(0.5, color=TXT, linestyle='--', linewidth=1)
    ax.set_yticks(range(len(sep)), [s[0] for s in sep])
    ax.invert_yaxis()
    ax.set_xlim(0.45, max(s[1] for s in sep) + 0.08)
    for i, s in enumerate(sep):
        ax.annotate(f'{num(s[1], 2)} (quem saiu tem valor {s[2]})', (s[1], i), xytext=(4, 0), textcoords='offset points', va='center', fontsize=8)
    ax.set_xlabel('AUC univariada (0,50 = acaso; 1,00 = separa perfeitamente)')
    ax.set_title('Qual variável, sozinha, mais separa quem saiu de quem ficou?', loc='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '05_separacao_auc.png')

    # 6. Boxplots por cluster das quatro variáveis que definem os perfis.
    chave = ['treinos_bi_2m', 'sessoes_app_2m', 'tempo_assinatura_dias', 'fracao_ar_livre']
    fig, axs = plt.subplots(1, 4, figsize=(15, 4.4))
    for ax, c in zip(axs, chave):
        dados = [df.loc[df.cluster_id == k, c] for k in range(5)]
        bp = ax.boxplot(dados, tick_labels=[f'C{k}' for k in range(5)], showfliers=False, patch_artist=True, widths=0.55,
                        medianprops={'color': TXT, 'linewidth': 1.4}, whiskerprops={'color': TXT2}, capprops={'color': TXT2})
        for k, patch in enumerate(bp['boxes']):
            patch.set(facecolor=CLUSTER_COR[k], edgecolor=CLUSTER_COR[k], alpha=0.85)
        ax.set_title(VARS[c], fontsize=9, loc='left')
    fig.suptitle('O que distingue cada cluster? (C0 Moderados guiados · C1 Frequentes · C2 Moderados ao ar livre · C3 Pouco ativos · C4 Novos em aceleração)',
                 x=0.01, ha='left', fontsize=10.5)
    fig.tight_layout()
    salvar(fig, '06_boxplot_clusters.png')

    # 7. Churn por cluster com intervalo de Wilson e participação no churn total.
    g = df.groupby('cluster_id').churn_setembro.agg(['sum', 'size'])
    p = g['sum'] / g['size']
    z = 1.96
    centro = (p + z * z / (2 * g['size'])) / (1 + z * z / g['size'])
    meia = z * np.sqrt(p * (1 - p) / g['size'] + z * z / (4 * g['size'] ** 2)) / (1 + z * z / g['size'])
    ordem = p.sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for i, k in enumerate(ordem):
        ax.barh(i, p[k] * 100, color=CLUSTER_COR[k], height=0.6)
        ax.errorbar(p[k] * 100, i, xerr=[[(p[k] - (centro[k] - meia[k])) * 100], [((centro[k] + meia[k]) - p[k]) * 100]], color=TXT, capsize=3, linewidth=1)
        ax.annotate(f"{pct(p[k] * 100, 2)} · {num(g.loc[k, 'size'])} assinantes · {pct(g.loc[k, 'sum'] / y.sum() * 100)} das saídas",
                    ((centro[k] + meia[k]) * 100, i), xytext=(6, 0), textcoords='offset points', va='center', fontsize=8)
    ax.axvline(base_churn, color=TXT, linestyle='--', linewidth=1)
    ax.set_yticks(range(5), [NOMES[k] for k in ordem])
    ax.invert_yaxis()
    ax.set_xlim(0, 24)
    ax.set_xlabel('churn em setembro (%) com intervalo de 95% (Wilson); tracejado = base')
    ax.set_title('Quanto cada cluster saiu em setembro?', loc='left', fontsize=11)
    fig.tight_layout()
    salvar(fig, '07_churn_por_cluster.png')

    escrever_md(df, base_churn, rho, sep, linhas, g)


def escrever_md(df, base_churn, rho, sep, linhas, g):
    y = df.churn_setembro
    md = ['# EDA · distribuições e correlação com o churn', '',
          f'Coorte: {num(len(df))} assinaturas pagantes em 01/09/2026; saída = assinatura terminada em setembro/2026 ({num(y.sum())} saídas, churn de {pct(base_churn, 2)}). '
          'Variáveis: as sete do K-Means, medidas em julho e agosto (antes da saída). Gerado por `src/eda/eda_correlacao.py` a partir de '
          '`src/etapa2/kmeans_reproducao.py`, que reproduz exatamente os cinco clusters publicados (tamanhos, churn e inércia 34.532). Só números agregados.', '',
          '## Gráficos e a pergunta que cada um responde', '',
          '| Arquivo | Pergunta |', '| --- | --- |',
          '| `01_distribuicoes_variaveis.png` | Como cada variável se distribui? A média está longe da mediana? |',
          '| `02_boxplot_saiu_ficou.png` | Quem saiu em setembro se comportava diferente em julho e agosto? |',
          '| `03_churn_por_faixa.png` | Em que faixa de cada variável o churn se concentra? |',
          '| `04_correlacao_spearman.png` | Quais variáveis andam juntas e quais acompanham a saída? |',
          '| `05_separacao_auc.png` | Qual variável, sozinha, mais separa quem saiu de quem ficou? |',
          '| `06_boxplot_clusters.png` | O que distingue cada cluster? |',
          '| `07_churn_por_cluster.png` | Quanto cada cluster saiu, com que incerteza e que parte das saídas concentra? |', '',
          '## Centro e dispersão de cada variável', '',
          '| Variável | Média | Mediana | Desvio padrão | CV | Mediana de quem ficou | Mediana de quem saiu |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for c, rot in VARS.items():
        s = df[c]
        md.append(f'| {rot} | {num(s.mean(), 2)} | {num(s.median(), 2)} | {num(s.std(), 2)} | {pct(s.std() / s.mean() * 100 if s.mean() else float("nan"), 0)} | '
                  f'{num(df.loc[y == 0, c].median(), 2)} | {num(df.loc[y == 1, c].median(), 2)} |')
    md += ['', '## Força de separação e correlação com a saída', '',
           '| Variável | AUC univariada | Direção | Spearman com churn |', '| --- | ---: | --- | ---: |']
    for rot, auc, dirc, r, p in sep:
        md.append(f'| {rot} | {num(auc, 3)} | quem saiu tem valor {dirc} | {num(r, 3)} |')
    md += ['', '## Correlação de Spearman entre as variáveis', '', '| | ' + ' | '.join(c.replace('_2m', '') for c in rho.columns) + ' |',
           '| --- |' + ' ---: |' * len(rho.columns)]
    for i, c in enumerate(rho.index):
        md.append(f'| {c.replace("_2m", "")} | ' + ' | '.join(num(v, 2) for v in rho.iloc[i]) + ' |')
    md += ['', '## Churn por faixa', '', '| Variável | Faixa | Assinantes | Churn |', '| --- | --- | ---: | ---: |']
    md += [f'| {v} | {f} | {num(n)} | {pct(c, 2)} |' for v, f, n, c in linhas]
    md += ['', '## Churn por cluster', '', '| Cluster | Assinantes | Saídas | Churn | % das saídas |', '| --- | ---: | ---: | ---: | ---: |']
    md += [f"| {NOMES[k]} | {num(g.loc[k, 'size'])} | {num(g.loc[k, 'sum'])} | {pct(g.loc[k, 'sum'] / g.loc[k, 'size'] * 100, 2)} | {pct(g.loc[k, 'sum'] / y.sum() * 100)} |"
           for k in g.index]
    md += ['', '## Limites', '',
           '- Correlação e AUC são associações observadas em um único mês (setembro/2026); não provam causa.',
           '- O churn de um mês depende do ciclo do plano: o anual só sai na renovação, o que mistura tempo de assinatura e oportunidade de sair.',
           '- AUC univariada mede quanto cada variável separa sozinha; não é desempenho de modelo preditivo (entrega de 20/12).', '']
    (OUT / 'eda_correlacao.md').write_text('\n'.join(md), encoding='utf-8')
    print('salvo saidas/eda/eda_correlacao.md')


if __name__ == '__main__':
    main()
