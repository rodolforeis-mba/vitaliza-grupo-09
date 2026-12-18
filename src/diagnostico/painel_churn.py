"""Diagnóstico · painel mês a mês dos pagantes ativos no início de cada mês (jan/2025 a set/2026).

Uma linha por assinante e mês, com o que se sabia no início do mês e se a pessoa saiu naquele mês.
Mesma definição do enunciado e de src/validacao/recalculo_valores.py: ativo em D = início antes de D e
sem fim antes de D; perda no mês M = fim dentro de M; churn = perdas ÷ ativos no início do mês.

Colunas extras para achar causas: plano, canal de cobrança, sistema do celular, canal de aquisição,
tempo de casa, mês de aniversário do anual e o motivo do fim registrado em assinaturas.csv.

Plano e canal vêm do retrato de 01/10: nos eventos, nenhum assinante troca de plano nem de canal
(conferido: 0 de 32.583 contas com mais de um plano; 0 com mais de um canal).

Saída: dados/processados/diagnostico/painel_mensal.parquet (fora do Git).
Execução: python src/diagnostico/painel_churn.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/etapa1'))
from regras import assinantes_pagantes  # noqa: E402

RAW = ROOT / 'dados/brutos'
OUT = ROOT / 'dados/processados/diagnostico'
MESES = pd.date_range('2025-01-01', '2026-09-01', freq='MS')


def ler(nome, **kw):
    df = pd.read_csv(RAW / nome, dtype=str, keep_default_na=False, **kw)
    print(f'{nome}: {len(df):,} linhas')
    return df


def painel():
    a = ler('assinaturas.csv')
    u = ler('usuarios.csv', usecols=['user_id', 'email', 'sistema', 'canal_aquisicao', 'relogio_conectado'])
    a['ini'] = pd.to_datetime(a.inicio)
    a['fim'] = pd.to_datetime(a.data_fim.replace('', None))
    pag = a[assinantes_pagantes(a, u)].copy()
    print(f'assinaturas → pagantes: {len(a):,} → {len(pag):,}')
    u['sistema'] = u.sistema.str.lower()
    pag = pag.merge(u[['user_id', 'sistema', 'canal_aquisicao', 'relogio_conectado']], on='user_id', how='left')
    print(f'junção com usuarios.csv: {len(pag):,} linhas (sem conta: {pag.sistema.isna().sum()})')

    partes = []
    for m in MESES:
        b = pag[(pag.ini < m) & (pag.fim.isna() | (pag.fim >= m))].copy()
        b['mes'] = m.strftime('%Y-%m')
        b['perda'] = (b.fim < m + pd.offsets.MonthBegin()).astype(int)
        b['casa_m'] = (m - b.ini).dt.days / 30.44
        b['aniversario'] = (b.plano_atual == 'anual') & (b.ini.dt.month == m.month) & (b.casa_m > 6)
        partes.append(b)
    cols = ['user_id', 'mes', 'plano_atual', 'canal_cobranca', 'sistema', 'canal_aquisicao', 'relogio_conectado',
            'ini', 'casa_m', 'aniversario', 'perda', 'motivo_fim']
    s = pd.concat(partes)[cols]
    s['faixa_casa'] = pd.cut(s.casa_m, [0, 3, 12, 24, 1e9], labels=['até 3 meses', '3 a 12 meses',
                                                                    '12 a 24 meses', 'mais de 24 meses'])
    return s


if __name__ == '__main__':
    s = painel()
    print(f'painel: {len(s):,} linhas (assinante × mês), {s.user_id.nunique():,} assinantes')
    t = s.groupby('mes').agg(ativos=('perda', 'size'), perdas=('perda', 'sum'))
    t['churn_pct'] = (100 * t.perdas / t.ativos).round(1)
    print(t.to_string())
    print('média 2025:', t.loc[:'2025-12', 'churn_pct'].mean().round(2),
          '· média jan-set 2026:', t.loc['2026-01':, 'churn_pct'].mean().round(2))
    OUT.mkdir(parents=True, exist_ok=True)
    s.to_parquet(OUT / 'painel_mensal.parquet', index=False)
    print('salvo:', OUT / 'painel_mensal.parquet')
