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

def objetivo(s):
    """Codificação multitemática, transparente; não publica texto livre."""
    import unicodedata
    s=unicodedata.normalize('NFKD',str(s).lower()).encode('ascii','ignore').decode().strip()
    regras={'peso':['emagrec','perder peso','perda de peso','secar','gordura'],'condicionamento':['condicionamento','resistencia','folego','performance','desempenho'],'forca_massa':['muscul','hipertrof','massa','forca'],'saude_bem_estar':['saude','bem estar','bem-estar','qualidade de vida','estresse'],'habito':['habito','rotina','constancia','sedentar','disciplina'],'modalidade':['corrid','caminh','pedal','ciclismo','yoga','pilates']}
    return [k for k,v in regras.items() if any(t in s for t in v)] or (['outro_nao_classificado'] if s else ['nao_informado'])
def onboarding(a):
    o=ler('onboarding.csv')
    o['dt']=local(o.respondido_em)
    o=o[o.dt.lt(OBS)].sort_values('dt',kind='stable').drop_duplicates('user_id',keep='last')
    o=o[['user_id','nivel','dias_por_semana','objetivo_texto']]
    a=juntar(a,o)
    a['nivel']=a.nivel.astype('string').str.strip().str.lower().replace('',pd.NA)
    dias=a.dias_por_semana.astype('string').str.strip().str.extract(r'^([1-7])(?:\\s*(?:dias?)?)?$',expand=False)
    a['dias_pretendidos']=pd.to_numeric(dias,errors='coerce')
    a['objetivos']=a.objetivo_texto.fillna('').map(objetivo)
    return a.drop(columns=['objetivo_texto','dias_por_semana'])
def perfil(a):
    cols=['faixa_idade','sexo','uf','regiao','plano_historico','canal_historico','canal_aquisicao','faixa_tempo','sistema','relogio_conectado','nivel','dias_pretendidos']
    linhas=[]
    for c in cols:
        s=a[c].astype('string').fillna('não informado')
        for k,n in s.value_counts().items():
            linhas.append((c,k,int(n),len(a),100*n/len(a)))
    for k,n in a.objetivos.explode().value_counts().items():
        linhas.append(('objetivo_multirresposta',k,int(n),len(a),100*n/len(a)))
    return pd.DataFrame(linhas,columns=['dimensao','categoria','n','denominador','pct'])
