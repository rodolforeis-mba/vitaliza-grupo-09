"""Contas do app, sem tela: carrega o modelo e a amostra, calcula o score e aplica a regra de contato.

O modelo e a regra são os mesmos de src/modelo/: aqui nada é refeito, só chamado para uma pessoa por vez.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

AQUI = Path(__file__).resolve().parent
ROOT = AQUI.parents[1]
sys.path.insert(0, str(ROOT / 'src/modelo'))
from pontuar import decidir, faixa, motivos, situacao

DEMO = AQUI / 'demonstracao'
MENSAGENS = DEMO / 'mensagens.json'
MIN_TESTE = 30  # abaixo disso, a taxa observada é instável e não aparece


def carregar_modelo():
    """Remonta a regressão logística a partir dos pesos salvos em modelo.json."""
    p = json.loads((DEMO / 'modelo.json').read_text(encoding='utf-8'))
    esc, reg = StandardScaler(), LogisticRegression()
    esc.mean_, esc.scale_, esc.n_features_in_ = np.array(p['media']), np.array(p['escala']), len(p['atributos'])
    esc.var_ = esc.scale_ ** 2
    reg.coef_, reg.intercept_ = np.array([p['pesos']]), np.array([p['intercepto']])
    reg.classes_, reg.n_features_in_ = np.array([0, 1]), len(p['atributos'])
    return make_pipeline(esc, reg), p['atributos'], p['corte_whatsapp']


MODELO, ATRIBUTOS, CORTE = carregar_modelo()


def pontuar(x):
    """Roda o modelo e a regra. Devolve a tabela com score, faixa, motivos e decisão."""
    r = x.copy()
    r['score'] = MODELO.predict_proba(r[ATRIBUTOS].to_numpy(float))[:, 1]
    r['faixa'], r['situacao'] = faixa(r.score), situacao(r)
    r['user_id'] = r.codigo
    r = decidir(r, corte_whatsapp=CORTE)
    r['motivos'] = motivos(MODELO, r)
    return r.drop(columns='user_id')


def carregar_amostra():
    return pontuar(pd.read_csv(DEMO / 'amostra.csv'))


def simular(pessoa, treinos_30d, sessoes_app, renovacao_desligada, recusa):
    """Muda o comportamento da pessoa e roda tudo de novo. Os campos que dependem dos treinos acompanham."""
    p = dict(pessoa)
    if treinos_30d != p['treinos_30d']:
        p['dias_sem_treinar'] = max(p['dias_sem_treinar'], 30) if treinos_30d == 0 else min(p['dias_sem_treinar'], round(30 / treinos_30d))
    total = treinos_30d + p['treinos_31_60d']
    p.update(treinos_30d=treinos_30d, sessoes_app_mes=sessoes_app, renovacao_desligada=int(renovacao_desligada), recusas_90d=int(recusa),
             queda_treinos=(p['treinos_31_60d'] - treinos_30d) / (total + 2), sem_treino_60d=int(total == 0))
    return pontuar(pd.DataFrame([p])).iloc[0].to_dict()


def taxa_observada(l):
    """Saída real no teste (31/07 a 29/09) para a mesma situação e faixa, ou None se o grupo for pequeno."""
    t = pd.read_csv(ROOT / 'saidas/modelo/score_por_situacao.csv')
    t = t[t.situacao.eq(l['situacao']) & t.faixa.eq(l['faixa']) & t.assinantes_teste.ge(MIN_TESTE)]
    return None if t.empty else (float(t.saida_real_teste.iloc[0]), int(t.assinantes_teste.iloc[0]))


def mensagens_prontas():
    """Mensagens geradas antes pela IA (pregerar.py), para o app funcionar sem chave."""
    return json.loads(MENSAGENS.read_text(encoding='utf-8')) if MENSAGENS.exists() else {}
