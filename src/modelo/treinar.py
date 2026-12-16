"""T2 · Treina e compara os modelos de saída em 60 dias.

Treino no retrato de 31/05/2026 e teste no de 31/07/2026. Parâmetros e modelo escolhidos só no treino,
por validação cruzada; o teste é usado uma vez, para medir.

Executar da raiz, depois de base.py: python src/modelo/treinar.py
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from base import ATRIBUTOS, GRUPOS, OUT, PROC, RAW

SEMENTE = 42
CAPACIDADE = 1800  # 1.500 mensagens de WhatsApp + 300 atendimentos do CS por mês
CV = StratifiedKFold(5, shuffle=True, random_state=SEMENTE)
CANDIDATOS = {
    'Regressão logística': (make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
                            {'logisticregression__C': [0.01, 0.1, 1, 10]}),
    'Árvore de decisão': (DecisionTreeClassifier(random_state=SEMENTE),
                          {'max_depth': [3, 4, 5, 6, 8], 'min_samples_leaf': [25, 50, 100]}),
    'Random Forest': (RandomForestClassifier(400, random_state=SEMENTE, n_jobs=-1),
                      {'min_samples_leaf': [5, 10, 20, 40], 'max_features': ['sqrt', 0.5]}),
    'Boosting': (HistGradientBoostingClassifier(random_state=SEMENTE, early_stopping=False),
                 {'learning_rate': [0.03, 0.1], 'max_iter': [100, 200], 'max_leaf_nodes': [7, 15], 'min_samples_leaf': [40]}),
}


def topo(prob, n):
    """Marca os n maiores riscos (empate resolvido pela ordem original)."""
    m = np.zeros(len(prob), dtype=bool)
    m[np.argsort(-np.asarray(prob), kind='stable')[:n]] = True
    return m


def corte(y, prob, n):
    """Matriz de confusão e métricas quando se contatam os n maiores riscos."""
    y, m = np.asarray(y).astype(bool), topo(prob, n)
    vp, fp, fn, vn = int((m & y).sum()), int((m & ~y).sum()), int((~m & y).sum()), int((~m & ~y).sum())
    p, r = vp / max(vp + fp, 1), vp / max(vp + fn, 1)
    return {'contatados': n, 'vp': vp, 'fp': fp, 'fn': fn, 'vn': vn, 'precisao': p, 'recall': r,
            'f1': 2 * p * r / max(p + r, 1e-9), 'lift': p / y.mean()}


def medir(y, prob, n=CAPACIDADE):
    return {'auc_roc': roc_auc_score(y, prob), 'auc_pr': average_precision_score(y, prob),
            'brier': brier_score_loss(y, prob), **corte(y, prob, n)}


def bootstrap(y, p, ref, rodadas=1000):
    """Intervalos de 95% da AUC e da diferença de AUC para o modelo de referência."""
    rng, y = np.random.default_rng(SEMENTE), np.asarray(y)
    a, d = [], []
    for _ in range(rodadas):
        i = rng.integers(0, len(y), len(y))
        v = roc_auc_score(y[i], p[i])
        a.append(v); d.append(v - roc_auc_score(y[i], ref[i]))
    return np.percentile(a, [2.5, 97.5]), np.percentile(d, [2.5, 97.5])


def importancia(modelo, x, y, rodadas=10):
    """Quanto a AUC do teste cai quando se embaralha um grupo inteiro de atributos entre as pessoas."""
    rng, base = np.random.default_rng(SEMENTE), roc_auc_score(y, modelo.predict_proba(x)[:, 1])
    linhas = []
    for g, cols in GRUPOS.items():
        q = []
        for _ in range(rodadas):
            z = x.copy()
            z[cols] = x[cols].to_numpy()[rng.permutation(len(x))]
            q.append(base - roc_auc_score(y, modelo.predict_proba(z)[:, 1]))
        linhas.append({'grupo': g, 'queda_auc': np.mean(q), 'desvio': np.std(q)})
    return pd.DataFrame(linhas).sort_values('queda_auc', ascending=False)


def recortes(t):
    camp = pd.read_csv(RAW / 'campanha_ago26.csv', usecols=['user_id', 'grupo']).set_index('user_id').grupo
    g = t.user_id.map(camp)
    return {'todos': t.plano.notna(), 'renovação ligada': t.renovacao_desligada.eq(0),
            'renovação desligada': t.renovacao_desligada.eq(1), 'mensal': t.plano.eq('mensal'),
            'mensal com renovação ligada': t.plano.eq('mensal') & t.renovacao_desligada.eq(0),
            'anual que renova em 60 dias': t.anual_renova_60d.eq(1),
            'anual que renova em 60 dias, renovação ligada': t.anual_renova_60d.eq(1) & t.renovacao_desligada.eq(0),
            'anual fora da renovação': t.plano.eq('anual') & t.anual_renova_60d.eq(0),
            'controle da campanha de 10/08': g.eq('controle'), 'recebeu mensagem em 10/08': g.notna() & g.ne('controle')}


def executar():
    tr, te = pd.read_parquet(PROC / 'base_treino.parquet'), pd.read_parquet(PROC / 'base_teste.parquet')
    y, yt = tr.saiu_60d.astype(int), te.saiu_60d.astype(int).to_numpy()
    print(f'treino {len(tr):,} ({y.sum():,} saídas) | teste {len(te):,} ({yt.sum():,} saídas) | {len(ATRIBUTOS)} atributos')

    modelos, prob, linhas, params = {}, {}, [], {}
    for nome, (est, grade) in CANDIDATOS.items():
        b = GridSearchCV(est, grade, scoring='average_precision', cv=CV, n_jobs=-1 if nome != 'Random Forest' else 1).fit(tr[ATRIBUTOS], y)
        oof = cross_val_predict(b.best_estimator_, tr[ATRIBUTOS], y, cv=CV, method='predict_proba')[:, 1]
        modelos[nome], prob[nome], params[nome] = b.best_estimator_, b.predict_proba(te[ATRIBUTOS])[:, 1], b.best_params_
        linhas.append({'modelo': nome, 'cv_auc_roc': roc_auc_score(y, oof), 'cv_auc_pr': average_precision_score(y, oof), **medir(yt, prob[nome])})
        print(nome, b.best_params_, {k: round(v, 3) for k, v in linhas[-1].items() if k != 'modelo'})
    escolhido = max(linhas, key=lambda r: r['cv_auc_pr'])['modelo']
    print('escolhido pela validação cruzada no treino:', escolhido)

    # referências: regra de uma variável e o mesmo modelo sem a renovação desligada
    rng = np.random.default_rng(SEMENTE)
    linhas.append({'modelo': 'Regra: renovação desligada', **medir(yt, te.renovacao_desligada * .5 + rng.random(len(te)) * 1e-3)})
    sem = [c for c in ATRIBUTOS if c != 'renovacao_desligada']
    from sklearn.base import clone
    ps = clone(modelos[escolhido]).fit(tr[sem], y).predict_proba(te[sem])[:, 1]
    linhas.append({'modelo': f'{escolhido} sem renovação desligada', **medir(yt, ps)})
    for r in linhas:
        if r['modelo'] in prob:
            (r['auc_inf'], r['auc_sup']), (r['dif_logistica_inf'], r['dif_logistica_sup']) = bootstrap(yt, prob[r['modelo']], prob['Regressão logística'])
    comp = pd.DataFrame(linhas)

    m, p = modelos[escolhido], prob[escolhido]
    rec = []
    for nome, f in recortes(te).items():
        f = f.to_numpy(dtype=bool)
        s = {'recorte': nome, 'assinantes': int(f.sum()), 'saidas': int(yt[f].sum()), 'pct_saida': 100 * yt[f].mean(),
             'score_medio': 100 * p[f].mean(), 'auc_roc': roc_auc_score(yt[f], p[f]), 'auc_sem_renovacao_desligada': roc_auc_score(yt[f], ps[f])}
        c = topo(p, CAPACIDADE)
        s.update(contatados=int((c & f).sum()), acertos=int((c & f & (yt == 1)).sum()), perdidos=int((~c & f & (yt == 1)).sum()))
        rec.append(s)
    cortes = pd.DataFrame([corte(yt, p, n) for n in [300, 600, 900, 1200, 1500, 1800, 2400, 3600, 5000]])
    q = pd.DataFrame({'y': yt, 'p': p}).sort_values('p', ascending=False, kind='stable')
    q['decil'] = np.arange(len(q)) * 10 // len(q) + 1
    cal = q.groupby('decil').agg(assinantes=('y', 'size'), score_medio=('p', 'mean'), saida_real=('y', 'mean'), saidas=('y', 'sum')).reset_index()
    coef = pd.Series(modelos['Regressão logística'][-1].coef_[0], index=ATRIBUTOS)
    coef = pd.DataFrame({'atributo': coef.index, 'peso': coef.values, 'razao_de_chances': np.exp(coef.values)}).sort_values('peso', key=abs, ascending=False)

    comp.round(4).to_csv(OUT / 'comparacao_modelos.csv', index=False)
    pd.DataFrame(rec).round(4).to_csv(OUT / 'erros_por_recorte.csv', index=False)
    cortes.round(4).to_csv(OUT / 'precisao_recall_por_corte.csv', index=False)
    cal.round(4).to_csv(OUT / 'calibracao_decis.csv', index=False)
    coef.round(4).to_csv(OUT / 'pesos_logistica.csv', index=False)
    imp = importancia(m, te[ATRIBUTOS], yt)
    imp.round(4).to_csv(OUT / 'importancia_grupos.csv', index=False)
    joblib.dump({'modelo': m, 'nome': escolhido, 'atributos': ATRIBUTOS, 'treino': '2026-05-31'}, PROC / 'modelo.joblib')
    te.assign(score=p, score_sem_renovacao=ps)[['user_id', 'score', 'score_sem_renovacao', 'saiu_60d']].to_parquet(PROC / 'score_teste.parquet', index=False)
    (OUT / 'parametros.json').write_text(json.dumps({'escolhido': escolhido, 'parametros': params}, ensure_ascii=False, indent=1), encoding='utf-8')
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    for t in (comp, pd.DataFrame(rec), cortes, cal, imp, coef.head(14)):
        print('\n' + t.round(3).to_string(index=False))


if __name__ == '__main__':
    executar()
