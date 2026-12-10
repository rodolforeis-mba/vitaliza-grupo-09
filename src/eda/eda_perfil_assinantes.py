"""EDA anterior à segmentação: coorte 01/09, janela jul-ago, sem desfecho.
Executar da raiz: python src/eda/eda_perfil_assinantes.py.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/'dados/brutos'
OUT=ROOT/'saidas/eda/perfil_assinantes'
sys.path.insert(0,str(ROOT/'src/etapa1'))
from regras import assinantes_pagantes
OBS=pd.Timestamp('2026-09-01')
INI=pd.Timestamp('2026-07-01')
def ler(nome):
    x=pd.read_csv(RAW/nome,dtype='string',keep_default_na=False)
    print(nome,len(x))
    return x
def local(s):
    s=s.astype('string')
    return pd.to_datetime(s.str.replace('Z','',regex=False),format='mixed',errors='coerce')-pd.to_timedelta(s.str.endswith('Z',na=False).astype(int)*3,unit='h')
def juntar(a,b):
    n=len(a)
    c=a.merge(b,on='user_id',how='left',validate='one_to_one')
    assert len(c)==n
    print('junção:',n,'->',len(c))
    return c
def coorte():
    u=ler('usuarios.csv')
    a=ler('assinaturas.csv')
    a['inicio_dt']=pd.to_datetime(a.inicio,errors='coerce')
    fim=pd.to_datetime(a.data_fim,errors='coerce')
    a=a.loc[assinantes_pagantes(a,u)&a.inicio_dt.lt(OBS)&(fim.isna()|fim.ge(OBS)),['user_id','inicio_dt','plano_atual','canal_cobranca']].copy()
    print('coorte:',len(a))
    e=ler('eventos_assinatura.csv')
    e['dt']=local(e.data_hora)
    e=e[e.dt.lt(OBS)&e.evento.isin(['assinatura_iniciada','renovacao'])&e.plano.isin(['mensal','anual'])].sort_values('dt',kind='stable').drop_duplicates('user_id',keep='last')
    a=juntar(a,e[['user_id','plano','canal_cobranca']].rename(columns={'canal_cobranca':'canal_evento'}))
    # Não imputar plano histórico com informação posterior ao corte.
    a['plano_historico']=a.plano
    a['canal_historico']=a.canal_evento
    print('sem evento de plano anterior ao corte:',a.plano.isna().sum())
    a=a.drop(columns=['plano_atual','canal_cobranca','plano','canal_evento'])
    a['tempo_assinatura_dias']=(OBS-a.inicio_dt).dt.days
    a=juntar(a,u[['user_id','data_nascimento','sexo','uf','canal_aquisicao','sistema','relogio_conectado']])
    idade=np.floor((OBS-pd.to_datetime(a.data_nascimento,errors='coerce')).dt.days/365.2425)
    a['idade']=idade.where(idade.between(0,115))
    a['faixa_idade']=pd.cut(a.idade,[-1,17,24,34,44,54,64,115],labels=['0-17','18-24','25-34','35-44','45-54','55-64','65+'])
    a['faixa_tempo']=pd.cut(a.tempo_assinatura_dias,[-1,30,90,180,365,730,np.inf],labels=['até 30d','31-90d','91-180d','181-365d','1-2 anos','mais de 2 anos'])
    for c in ['sexo','uf','canal_aquisicao','sistema','relogio_conectado']:
        a[c]=a[c].astype('string').str.strip().str.lower().replace('',pd.NA)
    a['sexo']=a.sexo.replace({'f':'feminino','m':'masculino'})
    regioes={'norte':'ac ap am pa ro rr to','nordeste':'al ba ce ma pb pe pi rn se','centro-oeste':'df go mt ms','sudeste':'es mg rj sp','sul':'pr rs sc'}
    a['regiao']=a.uf.map({uf:reg for reg,ufs in regioes.items() for uf in ufs.split()})
    return a
