"""Gráficos da avaliação do modelo de saída em 60 dias (teste de 31/07).

Lê o que treinar.py e corte_contatavel.py gravaram; não treina nada de novo. Cada gráfico compara a base toda
com o público que de fato recebe contato (mensal com renovação ligada), porque é nele que o modelo é usado.
Gera os PNG em saidas/modelo/. Rodar da raiz, depois de treinar.py: python src/modelo/graficos.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / 'dados/processados/modelo'
OUT = ROOT / 'saidas/modelo'
AZUL, LARANJA, CINZA, TEXTO, SUAVE, CLARO = '#257de0', '#f47230', '#9c9c9c', '#191919', '#666666', '#bcd6f5'
NOTA = 'Teste: retrato de 31/07/2026, saída até 29/09. '

plt.rcParams.update({'font.size': 10, 'text.color': TEXTO, 'axes.labelcolor': SUAVE, 'xtick.color': SUAVE,
                     'ytick.color': SUAVE, 'axes.edgecolor': '#d0d0d0', 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titlelocation': 'left', 'axes.titlesize': 11,
                     'axes.titleweight': 'bold'})


def br(v, d=0):
    return f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def pct(v, d=0):
    return br(100 * v, d) + '%'


def salvar(fig, nome, titulo, nota):
    fig.suptitle(titulo, x=.02, ha='left', fontsize=13, fontweight='bold')
    fig.text(.02, .012, nota, fontsize=8, color=SUAVE)
    fig.tight_layout(rect=(0, .05, 1, .95))
    fig.savefig(OUT / nome, dpi=150, facecolor='white')
    plt.close(fig)
    print('Gerado:', (OUT / nome).relative_to(ROOT))


def dados():
    s = pd.read_parquet(PROC / 'score_teste.parquet')
    b = pd.read_parquet(PROC / 'base_teste.parquet', columns=['user_id', 'plano_anual', 'renovacao_desligada'])
    t = s.merge(b, on='user_id', validate='one_to_one')
    m = t[t.plano_anual.eq(0) & t.renovacao_desligada.eq(0)]
    return t, m


def comparacao():
    c = pd.read_csv(OUT / 'comparacao_modelos.csv').iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    y = np.arange(len(c))
    cor = [AZUL if n == 'Regressão logística' else CINZA for n in c.modelo]
    ax.hlines(y, c.auc_inf.fillna(c.auc_roc), c.auc_sup.fillna(c.auc_roc), color=cor, lw=2)
    ax.scatter(c.auc_roc, y, color=cor, s=48, zorder=3)
    for i, (v, lo, hi) in enumerate(zip(c.auc_roc, c.auc_inf, c.auc_sup)):
        txt = br(v, 3) + ('' if pd.isna(lo) else f'  ({br(lo, 3)} a {br(hi, 3)})')
        ax.text((hi if pd.notna(hi) else v) + .004, i, txt, va='center', fontsize=8.5, color=SUAVE)
    ax.set_yticks(y, c.modelo, color=TEXTO); ax.tick_params(axis='y', length=0)
    ax.set_xlabel('AUC no teste (intervalo de 95% por bootstrap)'); ax.set_xlim(c.auc_roc.min() - .03, 1.06)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 2)))
    salvar(fig, 'comparacao_modelos.png', 'Os quatro modelos empatam; a regressão logística foi escolhida por ser explicável',
           NOTA + 'saidas/modelo/comparacao_modelos.csv. A regra "renovação desligada" é a referência sem modelo.')


def curvas(t, m):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4))
    for d, cor, rot in [(t, CINZA, 'base toda'), (m, AZUL, 'mensal com renovação ligada')]:
        fpr, tpr, _ = roc_curve(d.saiu_60d, d.score)
        from sklearn.metrics import roc_auc_score, average_precision_score
        a1.plot(fpr, tpr, color=cor, lw=2, label=f'{rot}: AUC {br(roc_auc_score(d.saiu_60d, d.score), 2)}')
        p, r, _ = precision_recall_curve(d.saiu_60d, d.score)
        a2.plot(r, p, color=cor, lw=2, label=f'{rot}: AUC-PR {br(average_precision_score(d.saiu_60d, d.score), 2)}')
        a2.axhline(d.saiu_60d.mean(), color=cor, lw=1, ls=':')
    a1.plot([0, 1], [0, 1], color='#d0d0d0', lw=1)
    a1.set_title('Curva ROC'); a1.set_xlabel('parte de quem ficou que o modelo aponta'); a1.set_ylabel('parte de quem saiu que o modelo aponta')
    a2.set_title('Precisão × recall'); a2.set_xlabel('recall: parte de quem saiu que é contatada'); a2.set_ylabel('precisão: parte dos contatados que saiu')
    a1.legend(frameon=False, fontsize=8.5, loc='lower right')
    a2.legend(frameon=False, fontsize=8.5, loc='center left', bbox_to_anchor=(.12, .5))
    for a in (a1, a2):
        a.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 1)))
        a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 1)))
    salvar(fig, 'curvas_roc_pr.png', 'Na base toda o modelo parece quase perfeito; no público contatado ele é modesto',
           NOTA + 'A linha pontilhada é a taxa de saída do público: o que se acertaria ao acaso.')


def cortes(t, m):
    c = pd.read_csv(OUT / 'precisao_recall_por_corte.csv')
    o = m.sort_values('score', ascending=False).saiu_60d.to_numpy()
    n = np.arange(100, len(o) + 1, 100)
    prec_m = np.array([o[:k].mean() for k in n]); rec_m = np.array([o[:k].sum() / o.sum() for k in n])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for a, x, pr, rc, marca, tit in [(a1, c.contatados, c.precisao, c.recall, 1800, 'Base toda (referência)'),
                                     (a2, n, prec_m, rec_m, 1500, 'Mensal com renovação ligada (quem recebe contato)')]:
        a.plot(x, pr, color=AZUL, lw=2); a.plot(x, rc, color=LARANJA, lw=2)
        a.axvline(marca, color=CINZA, lw=1, ls='--')
        i = int(np.argmin(np.abs(np.asarray(x) - marca)))
        a.text(marca, 1.02, f'{br(marca)} contatados', ha='center', fontsize=8.5, color=SUAVE)
        a.text(np.asarray(x)[-1], np.asarray(pr)[-1], ' precisão', color=AZUL, va='center', fontsize=9)
        a.text(np.asarray(x)[-1], np.asarray(rc)[-1], ' recall', color=LARANJA, va='center', fontsize=9)
        a.annotate(pct(np.asarray(pr)[i], 1), (marca, np.asarray(pr)[i]), xytext=(6, -14), textcoords='offset points', fontsize=8.5, color=AZUL)
        a.annotate(pct(np.asarray(rc)[i], 1), (marca, np.asarray(rc)[i]), xytext=(6, 6), textcoords='offset points', fontsize=8.5, color=LARANJA)
        a.set_title(tit); a.set_xlabel('quantos contatar, do maior score para o menor'); a.set_ylim(0, 1.08)
        a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: pct(v)))
    salvar(fig, 'corte_precisao_recall.png', 'Contatar mais aumenta o recall e reduz a precisão; o corte segue a capacidade do canal',
           NOTA + 'Corte adotado: 1.500 maiores scores do mensal com renovação ligada (teto de WhatsApp). saidas/modelo/corte_contatavel.csv')


def matriz(t, m):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for a, d, k, tit in [(axs[0], t, 1800, 'Base toda: 1.800 maiores scores'), (axs[1], m, 1500, 'Mensal, renovação ligada: 1.500 maiores')]:
        top = d.score.rank(ascending=False, method='first') <= k
        y = d.saiu_60d.astype(bool)
        v = np.array([[(top & y).sum(), (top & ~y).sum()], [(~top & y).sum(), (~top & ~y).sum()]])
        a.imshow(v / v.sum(), cmap='Blues', vmin=0, vmax=.9)
        rot = [['acerto', 'contato a mais'], ['perdido', 'fora, e ficou']]
        for i in range(2):
            for j in range(2):
                a.text(j, i, f'{br(v[i, j])}\n{rot[i][j]}', ha='center', va='center', fontsize=9,
                       color='white' if v[i, j] / v.sum() > .5 else TEXTO)
        a.set_xticks([0, 1], ['saiu', 'ficou']); a.set_yticks([0, 1], ['contatado', 'não contatado']); a.tick_params(length=0)
        a.set_title(tit)
    salvar(fig, 'matriz_confusao.png', 'Matriz de confusão no corte: quem o modelo aponta contra quem de fato saiu',
           NOTA + 'Linhas: decisão do modelo; colunas: o que aconteceu em 60 dias.')


def importancia():
    i = pd.read_csv(OUT / 'importancia_grupos.csv').sort_values('queda_auc')
    fig, ax = plt.subplots(figsize=(9, 4))
    b = ax.barh(i.grupo, i.queda_auc, xerr=i.desvio, color=[AZUL if v > .05 else CLARO for v in i.queda_auc], height=.6,
                error_kw={'ecolor': CINZA, 'lw': 1})
    ax.bar_label(b, [br(v, 3) for v in i.queda_auc], padding=6, fontsize=8.5, color=SUAVE)
    ax.set_xlabel('queda da AUC quando o grupo de atributos é embaralhado'); ax.tick_params(axis='y', length=0, colors=TEXTO)
    salvar(fig, 'importancia_grupos.png', 'O contrato pesa mais que o comportamento: plano, renovação e momento da renovação',
           NOTA + 'Importância por permutação, 10 rodadas; a barra fina é o desvio. saidas/modelo/importancia_grupos.csv')


def calibracao(m):
    c = pd.read_csv(OUT / 'calibracao_decis.csv')
    q = pd.qcut(m.score.rank(method='first'), 10, labels=False)
    cm = m.groupby(q).agg(score_medio=('score', 'mean'), saida_real=('saiu_60d', 'mean')).reset_index(drop=True)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    for a, d, tit in [(a1, c, 'Base toda'), (a2, cm, 'Mensal com renovação ligada')]:
        lim = max(d.score_medio.max(), d.saida_real.max()) * 1.08
        a.plot([0, lim], [0, lim], color='#d0d0d0', lw=1)
        a.plot(d.score_medio, d.saida_real, color=AZUL, lw=2, marker='o', ms=6)
        a.set_xlim(0, lim); a.set_ylim(0, lim); a.set_title(tit)
        a.set_xlabel('score médio do decil'); a.set_ylabel('saída real do decil')
        fmt = matplotlib.ticker.FuncFormatter(lambda v, _: pct(v))
        a.xaxis.set_major_formatter(fmt); a.yaxis.set_major_formatter(fmt)
    a2.text(.04, .92, 'abaixo da diagonal: o score\nfica acima da saída real', transform=a2.transAxes, fontsize=8.5, color=SUAVE, va='top')
    salvar(fig, 'calibracao_decis.png', 'O score ordena bem, mas no mensal fica acima da saída real',
           NOTA + 'Decis de score. Para estimar volume usa-se a taxa observada; o score serve para ordenar quem contatar.')


def recortes():
    r = pd.read_csv(OUT / 'erros_por_recorte.csv').iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    b = ax.barh(r.recorte, r.auc_roc, color=[CINZA if x == 'todos' else AZUL for x in r.recorte], height=.6)
    ax.bar_label(b, [f'{br(v, 2)}  ({br(n)} assinantes)' for v, n in zip(r.auc_roc, r.assinantes)], padding=4, fontsize=8.5, color=SUAVE)
    ax.axvline(.5, color='#d0d0d0', lw=1); ax.set_xlim(.4, 1.12); ax.set_xlabel('AUC no recorte (0,5 = acaso)')
    ax.tick_params(axis='y', length=0, colors=TEXTO)
    salvar(fig, 'auc_por_recorte.png', 'O modelo acerta fácil quem já desligou a renovação e erra mais no mensal',
           NOTA + 'saidas/modelo/erros_por_recorte.csv')


def main():
    t, m = dados()
    print(f'Teste: {len(t)} assinantes; mensal com renovação ligada: {len(m)}')
    comparacao(); curvas(t, m); cortes(t, m); matriz(t, m); importancia(); calibracao(m); recortes()


if __name__ == '__main__':
    main()
