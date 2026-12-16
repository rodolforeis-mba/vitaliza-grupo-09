"""Gera o que o app leva na entrega pública: uma amostra sem identificação e os pesos do modelo.

Da amostra saem ID, datas e contagens exatas. Os valores são arredondados em faixas, e só entra quem divide
a mesma combinação de perfil (plano, idade, tempo de casa, canal e persona) num grupo de pelo menos MIN_IGUAIS assinantes.
O score do app é recalculado sobre os valores arredondados; só fica quem mantém a faixa e a decisão oficiais.

Executar da raiz, depois de pontuar.py: python src/app/amostra.py
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[0] / 'modelo'))
from base import ATRIBUTOS, PROC
from pontuar import REGRA, decidir, faixa, situacao, sorteio

DEMO = AQUI / 'demonstracao'
MIN_IGUAIS = 20
PERFIL = ['plano', 'idade', 'tempo_casa_dias', 'canal', 'persona']
COLUNAS = ['codigo', 'plano', 'persona', 'objetivo', 'sorteio'] + ATRIBUTOS


def queda(r):
    """Mesma conta de base.py: queda de treinos entre os dois períodos, relativa ao total."""
    return (r['treinos_31_60d'] - r['treinos_30d']) / (r['treinos_30d'] + r['treinos_31_60d'] + 2)


def arredondar(x):
    """Troca valores exatos por faixas largas o bastante para não apontar uma pessoa."""
    r = x.copy()
    passo = lambda s, p: (s / p).round() * p
    r['idade'] = (x.idade // 10 * 10 + 5).clip(25, 65)
    r['tempo_casa_dias'] = np.where(x.tempo_casa_dias < 90, passo(x.tempo_casa_dias, 30), passo(x.tempo_casa_dias, 180)).clip(0, 1080).astype(int)
    r['dias_ate_renovacao'] = passo(x.dias_ate_renovacao, 5).clip(5).astype(int)
    for c in ['treinos_30d', 'treinos_31_60d']:
        r[c] = np.where(x[c] > 10, passo(x[c], 5), x[c])
    r['queda_treinos'] = queda(r)
    r['dias_sem_treinar'] = np.where(x.dias_sem_treinar > 7, passo(x.dias_sem_treinar, 5), x.dias_sem_treinar).clip(0, 60)
    r['parcela_ar_livre'] = passo(x.parcela_ar_livre, 0.25)
    r['sessoes_app_mes'] = np.where(x.sessoes_app_mes > 5, passo(x.sessoes_app_mes, 5), x.sessoes_app_mes)
    for c in ['recusas_90d', 'tickets_90d']:
        r[c] = x[c].clip(upper=1)
    return r


def executar(por_grupo=15, semente=42):
    DEMO.mkdir(exist_ok=True)
    modelo = joblib.load(PROC / 'modelo.joblib')['modelo']
    x = pd.read_parquet(PROC / 'score_3009.parquet')
    if not np.allclose(queda(x), x.queda_treinos):
        raise ValueError('queda_treinos mudou de definição em base.py')
    corte = float(x[x.canal_contato.eq('WhatsApp')].score.min())

    r = arredondar(x)
    r['sorteio'] = np.floor(sorteio(x.user_id, REGRA['semente']) * 100) / 100  # duas casas: não permite refazer o ID
    r['score'] = modelo.predict_proba(r[ATRIBUTOS])[:, 1]
    r['faixa'], r['situacao'] = faixa(r.score), situacao(r)
    r = decidir(r, corte_whatsapp=corte)
    r['iguais'] = r.groupby(PERFIL).user_id.transform('size')
    mesma = r.faixa.eq(x.faixa) & r.decisao.eq(x.decisao) & r.canal_contato.eq(x.canal_contato)
    ok = r[mesma & r.iguais.ge(MIN_IGUAIS)]
    print(f'assinantes: {len(x)} | mantêm faixa e decisão após arredondar: {mesma.sum()} | e dividem o perfil com {MIN_IGUAIS}+: {len(ok)}')

    s = ok.sample(frac=1, random_state=semente).groupby(['situacao', 'decisao', 'canal_contato']).head(por_grupo)
    s = s.sample(frac=1, random_state=semente + 1).reset_index(drop=True)
    s['codigo'] = [f'A-{i:03d}' for i in range(1, len(s) + 1)]
    s[COLUNAS].round(4).to_csv(DEMO / 'amostra.csv', index=False)
    json.dump({'_leia': 'Pesos da regressão logística de src/modelo/treinar.py. Não contém dado de assinante.', 'atributos': ATRIBUTOS,
               'media': modelo[0].mean_.tolist(), 'escala': modelo[0].scale_.tolist(), 'pesos': modelo[-1].coef_[0].tolist(),
               'intercepto': float(modelo[-1].intercept_[0]), 'corte_whatsapp': corte},
              (DEMO / 'modelo.json').open('w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'amostra: {len(s)} | menor grupo com o mesmo perfil: {s.iguais.min()} | corte do WhatsApp: {corte:.4f}')
    print(s.groupby(['situacao', 'decisao', 'canal_contato', 'faixa']).size().to_string())
    print(s.persona.value_counts().to_string())


if __name__ == '__main__':
    executar()
