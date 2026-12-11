"""EDA anterior à segmentação: coorte 01/09, janela jul-ago, sem desfecho.
Executar da raiz: python src/eda/eda_perfil_assinantes.py.
"""
from pathlib import Path
import re
import sys
import unicodedata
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
    if a.user_id.duplicated().any(): raise ValueError('Mais de uma assinatura elegível por conta; revisar cardinalidade')
    e=ler('eventos_assinatura.csv')
    e['dt']=local(e.data_hora)
    e=e[e.dt.lt(OBS)&e.evento.isin(['assinatura_iniciada','renovacao'])&e.plano.isin(['mensal','anual'])].sort_values('dt',kind='stable').drop_duplicates('user_id',keep='last')
    a=juntar(a,e[['user_id','plano','canal_cobranca']].rename(columns={'canal_cobranca':'canal_evento'}))
    # Não imputar plano histórico com informação posterior ao corte.
    a['plano_historico']=a.plano.astype('string').replace('',pd.NA)
    a['canal_historico']=a.canal_evento.astype('string').replace('',pd.NA)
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
    a['sexo']=a.sexo.replace({'f':'feminino','fem':'feminino','m':'masculino','masc':'masculino'})
    regioes={'norte':'ac ap am pa ro rr to','nordeste':'al ba ce ma pb pe pi rn se','centro-oeste':'df go mt ms','sudeste':'es mg rj sp','sul':'pr rs sc'}
    a['regiao']=a.uf.map({uf:reg for reg,ufs in regioes.items() for uf in ufs.split()})
    return a

# Tema do objetivo declarado. As categorias são as da Aula 5 de Tecnologia. As respostas repetem
# cerca de 40 frases, com erros de digitação e, às vezes, um prazo ou evento no fim.
SEM_RESPOSTA={'','nada','😂','.','x','sla','asdf','kkkk','nao sei','não sei','ok','-'}
FRASES={
    'saude':['cuidar da saude to sedentario','baixar o colesterol','parar de sentir dor','ter mais disposicao','medico mandou eu me mexer','controlar a pressao','stay healthy','feel better'],
    'estetica':['perder peso','secar a barriga','definir o corpo','ficar em forma','emagrecer','quero perder uns','lose weight','get fit'],
    'performance':['correr mais rapido','subir de nivel no pedal','evoluir na corrida','baixar meu tempo','melhorar meu pace','treinar com planilha','run a half marathon'],
    'social':['achar uma galera','treinar com o pessoal','fazer parte de um grupo','treinar junto com meu','me chamou pra gente treinar','ter companhia'],
    'mente':['ter um momento so meu','sair um pouco do celular','dormir melhor','desligar a cabeca','aliviar a ansiedade','cuidar da saude mental'],
}
PROVAS=['maratona','prova de 10k','um 5k','granfondo','desafio de 100km','pedal de 60km']
EVENTOS=['estar pronto','estar pronta']
def simplificar(s):
    s=unicodedata.normalize('NFKD',str(s).lower()).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]','',s)
def grafias(frase):
    """A frase sem espaços e com cada par de letras vizinhas trocado, que é o erro de digitação comum na base."""
    f=simplificar(frase)
    return {f}|{f[:i]+f[i+1]+f[i]+f[i+2:] for i in range(len(f)-1)}
GRAFIAS={tema:set().union(*map(grafias,frases)) for tema,frases in FRASES.items()}
GRAFIAS_PROVA=set().union(*map(grafias,PROVAS))
GRAFIAS_EVENTO=set().union(*map(grafias,EVENTOS))
def tema_objetivo(s):
    """Um tema por resposta. O objetivo vale mais que a prova ou o evento citado junto."""
    if pd.isna(s) or str(s).strip().lower() in SEM_RESPOSTA: return 'sem resposta útil'
    t=simplificar(s)
    for tema,gs in GRAFIAS.items():
        if any(g in t for g in gs): return tema
    if any(g in t for g in GRAFIAS_PROVA): return 'performance'
    if any(g in t for g in GRAFIAS_EVENTO): return 'evento pessoal'
    return 'outro'
def dias_semana(s):
    """Primeiro dígito da resposta; 'todos' vira 7; vazio e o resto ficam ausentes."""
    s=s.astype('string').str.strip().str.lower().replace('todos','7')
    return pd.to_numeric(s.str.extract(r'([1-7])',expand=False),errors='coerce')
def onboarding(a):
    o=ler('onboarding.csv')
    o['dt']=local(o.respondido_em)
    o=o[o.dt.lt(OBS)].sort_values('dt',kind='stable').drop_duplicates('user_id',keep='last')
    o=o[['user_id','nivel','dias_por_semana','objetivo_texto']]
    a=juntar(a,o)
    a['nivel']=a.nivel.astype('string').str.strip().str.lower().replace('',pd.NA)
    a['dias_pretendidos']=dias_semana(a.dias_por_semana)
    temas={x:tema_objetivo(x) for x in a.objetivo_texto.fillna('').unique()}
    a['tema_objetivo']=a.objetivo_texto.fillna('').map(temas)
    return a.drop(columns=['objetivo_texto','dias_por_semana'])
def perfil(a):
    cols=['faixa_idade','sexo','uf','regiao','plano_historico','canal_historico','canal_aquisicao','faixa_tempo','sistema','relogio_conectado','nivel','dias_pretendidos','tema_objetivo']
    linhas=[]
    for c in cols:
        s=a[c].astype('string').fillna('não informado')
        for k,n in s.value_counts().items():
            linhas.append((c,k,int(n),len(a),100*n/len(a)))
    return pd.DataFrame(linhas,columns=['dimensao','categoria','n','denominador','pct'])

def uso(a):
    m=ler('uso_mensal.csv')
    cols=['atividades','atividades_ar_livre','atividades_video','minutos','dias_ativos','sessoes_app']
    for mes,lab,ini,fim in [('2026-07','jul','2026-07-01','2026-08-01'),('2026-08','ago','2026-08-01','2026-09-01')]:
        x=m.loc[m.mes.eq(mes),['user_id']+cols].copy()
        x[cols]=x[cols].apply(pd.to_numeric,errors='coerce').where(lambda z:z>=0)
        x=x.rename(columns={c:c+'_'+lab for c in cols})
        x['registro_'+lab]=True
        a=juntar(a,x)
        a['registro_'+lab]=a['registro_'+lab].fillna(False).astype(bool)
        a['mes_completo_'+lab]=a.inicio_dt.le(pd.Timestamp(ini))
        a['dias_expostos_'+lab]=(pd.Timestamp(fim)-a.inicio_dt.clip(lower=pd.Timestamp(ini))).dt.days.clip(lower=0)
        # BI agrega a conta, inclusive uso potencial anterior à assinatura.
        a['estado_'+lab]=np.select([a['dias_expostos_'+lab].eq(0).to_numpy(dtype=bool),~a['registro_'+lab].to_numpy(dtype=bool),a['atividades_'+lab].eq(0).fillna(False).to_numpy(dtype=bool),a['atividades_'+lab].gt(0).fillna(False).to_numpy(dtype=bool)],['sem exposição pagante','sem registro','zero explícito','atividade positiva'],default='valor inválido')
    for c in cols:
        a[c+'_2m']=a[[c+'_jul',c+'_ago']].sum(axis=1,min_count=2)
    total=a.atividades_2m
    a['fracao_ar_livre_bi']=a.atividades_ar_livre_2m.div(total.where(total.gt(0))).where(a.atividades_ar_livre_2m.le(total))
    a['tendencia_comparavel']=((a.atividades_ago-a.atividades_jul)/(a.atividades_ago+a.atividades_jul+2)).where(a.mes_completo_jul&a.mes_completo_ago)
    return a
TIPO={'run':'corrida','walk':'caminhada','ride':'pedal','strength':'forca','força':'forca'}
def marcar_copias(t):
    """Pareamento 1:1 em janela de 5 min, mesma conta/tipo/duração, fontes distintas.
    Distância quando presente em ambos: tolerância max(0,1 km; 2%).
    Conserva primeira ocorrência, não encadeia cópias.
    """
    marcados=set()
    pares=0
    for _,g in t.groupby(['user_id','tipo_n','duracao_min'],sort=False):
        anteriores=[]
        for i,dt,origem,dist in g[['inicio_dt','origem','distancia_km']].itertuples():
            anteriores=[x for x in anteriores if (dt-x[1]).total_seconds()<=300]
            match=next((x for x in anteriores if x[2]!=origem and (pd.isna(dist) or pd.isna(x[3]) or abs(dist-x[3])<=max(.1,.02*max(dist,x[3])))),None)
            if match is not None:
                marcados.add(i); pares+=1
                anteriores.remove(match)
            else:
                anteriores.append((i,dt,origem,dist))
    return t.index.isin(marcados)
def treinos(a):
    t=pd.read_parquet(RAW/'atividades.parquet',columns=['user_id','inicio','tipo','duracao_min','distancia_km','origem'])
    print('treinos brutos:',len(t))
    t['inicio_dt']=pd.to_datetime(t.inicio,errors='coerce')
    t.loc[t.origem.eq('garmin'),'inicio_dt']-=pd.Timedelta(hours=3)
    t=t[t.user_id.isin(a.user_id)&t.inicio_dt.ge(INI-pd.Timedelta(minutes=5))&t.inicio_dt.lt(OBS)].copy()
    t['tipo_n']=t.tipo.astype('string').str.strip().str.lower().replace(TIPO)
    t['duracao_min']=pd.to_numeric(t.duracao_min,errors='coerce')
    t['distancia_km']=pd.to_numeric(t.distancia_km,errors='coerce')
    t=t.sort_values('inicio_dt',kind='stable').reset_index(drop=True)
    t['copia']=False
    eleg=t[t.duracao_min.gt(0)&t.tipo_n.notna()&t.origem.notna()]
    t.loc[eleg.index,'copia']=marcar_copias(eleg)
    t=t[t.inicio_dt.ge(INI)&t.inicio_dt.lt(OBS)].copy()
    v=t[~t.copia&t.duracao_min.gt(0)].copy()
    print('treinos janela:',len(t),'cópias:',int(t.copia.sum()),'válidos:',len(v))
    v['ar_livre']=v.tipo_n.isin(['corrida','caminhada','pedal'])
    v['sincronizado']=v.origem.isin(['garmin','apple_health'])
    # A origem de uma cópia removida não elimina a evidência de sincronização.
    sincron=t[t.origem.isin(['garmin','apple_health'])&t.duracao_min.gt(0)].groupby('user_id').size()
    ag=v.groupby('user_id').agg(treinos_validos=('tipo_n','size'),minutos_validos=('duracao_min','sum'),treinos_ar_livre=('ar_livre','sum'),treinos_relogio_retidos=('sincronizado','sum')).reset_index()
    a=juntar(a,ag)
    for c in ag.columns.drop('user_id'):a[c]=a[c].fillna(0)
    a['registros_relogio']=a.user_id.map(sincron).fillna(0)
    a['usa_relogio_observado']=np.where(a.registros_relogio.gt(0),'sim','não observado')
    a['fracao_ar_livre_validos']=a.treinos_ar_livre.div(a.treinos_validos.where(a.treinos_validos.gt(0)))
    a['estado_treino']=np.select([a.treinos_validos.eq(0).to_numpy(dtype=bool),a.treinos_ar_livre.eq(0).to_numpy(dtype=bool)],['sem treino válido registrado','treinou sem outdoor'],default='treinou outdoor')
    mod=v.groupby('tipo_n',dropna=False).agg(treinos=('user_id','size'),assinantes=('user_id','nunique')).reset_index()
    mod['pct_assinantes']=100*mod.assinantes/len(a)
    mod['pct_treinos']=100*mod.treinos/len(v) if len(v) else np.nan
    return a,mod

def cruzar(a,x,y):
    v=a[x].astype('string').fillna('não informado')
    w=a[y].astype('string').fillna('não informado')
    tab=pd.crosstab(v,w).stack().rename('n').reset_index()
    tab.columns=['categoria','resultado','n']
    tab['denominador']=tab.groupby('categoria').n.transform('sum')
    tab['pct']=100*tab.n/tab.denominador
    tab.insert(0,'dimensao',x)
    tab.insert(1,'indicador',y)
    return tab
def estatistica(a):
    cols=['idade','tempo_assinatura_dias','atividades_2m','dias_ativos_2m','sessoes_app_2m','minutos_2m','treinos_validos','minutos_validos','fracao_ar_livre_bi','fracao_ar_livre_validos','tendencia_comparavel','dias_pretendidos']
    x=a[cols].apply(pd.to_numeric,errors='coerce').astype(float)
    desc=x.describe(percentiles=[.01,.25,.5,.75,.95,.99,.995]).T
    desc['ausentes']=x.isna().sum()
    desc['zeros']=x.eq(0).sum()
    desc['assimetria']=x.skew()
    desc['n_total']=len(x)
    corr=x.corr(method='spearman',min_periods=30)
    n=x.notna().astype(int).T.dot(x.notna().astype(int))
    pares=[]
    for i,c in enumerate(cols):
        for d in cols[i+1:]:
            if pd.notna(corr.loc[c,d]) and abs(corr.loc[c,d])>=.85:
                pares.append((c,d,corr.loc[c,d],n.loc[c,d]))
    return x,desc,corr,n,pd.DataFrame(pares,columns=['variavel_1','variavel_2','spearman','n_pares'])
def executar():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    OUT.mkdir(parents=True,exist_ok=True)
    a,mod=treinos(uso(onboarding(coorte())))
    assert a.user_id.is_unique
    if len(a)!=14319: raise ValueError(f'Coorte divergente: {len(a)}; conferir antes de publicar')
    prof=perfil(a)
    prof.to_csv(OUT/'perfil.csv',index=False)
    mod.to_csv(OUT/'modalidades.csv',index=False)
    cruz=pd.concat([cruzar(a,x,y) for x,y in [('faixa_idade','estado_treino'),('regiao','plano_historico'),('plano_historico','estado_treino'),('canal_aquisicao','estado_treino'),('relogio_conectado','usa_relogio_observado'),('usa_relogio_observado','estado_treino'),('faixa_tempo','estado_jul'),('faixa_tempo','estado_ago'),('nivel','estado_treino')]],ignore_index=True)
    cruz.to_csv(OUT/'cruzamentos.csv',index=False)
    x,desc,corr,n,pares=estatistica(a)
    desc.to_csv(OUT/'distribuicoes.csv')
    corr.to_csv(OUT/'correlacao_spearman.csv')
    n.to_csv(OUT/'correlacao_n_pares.csv')
    pares.to_csv(OUT/'redundancias.csv',index=False)
    estados=pd.concat([a[c].value_counts().rename('n').to_frame().assign(dimensao=c) for c in ['estado_jul','estado_ago','estado_treino','usa_relogio_observado']]).reset_index(names='categoria')
    estados['pct']=100*estados.n/len(a)
    estados.to_csv(OUT/'estados_atividade.csv',index=False)
    # Comparar fontes só quando ambas as observações mensais estão disponíveis.
    comp=a.assign(diferenca=a.treinos_validos-a.atividades_2m).groupby('usa_relogio_observado').agg(n=('user_id','size'),n_comparaveis=('diferenca','count'),mediana_diferenca=('diferenca','median'),mediana_treinos=('treinos_validos','median'))
    comp.to_csv(OUT/'comparacao_fontes.csv')
    # Exposição: distinguir assinantes novos de quem esteve elegível nos dois meses.
    exp=a.groupby(['mes_completo_jul','mes_completo_ago']).agg(n=('user_id','size'),n_tendencia=('tendencia_comparavel','count'),mediana_tendencia=('tendencia_comparavel','median'))
    exp.to_csv(OUT/'exposicao.csv')
    for c in ['faixa_idade','regiao','plano_historico','canal_aquisicao','tema_objetivo','relogio_conectado']:
        v=prof[prof.dimensao.eq(c)].sort_values('pct')
        fig,ax=plt.subplots(figsize=(9,max(3,len(v)*.38)))
        ax.barh(v.categoria,v.pct);ax.set_xlabel('% de todos os assinantes');ax.set_title(c.replace('_',' ').capitalize())
        fig.tight_layout();fig.savefig(OUT/(c+'.png'),dpi=150);plt.close(fig)
    for c in ['treinos_validos','minutos_validos','tempo_assinatura_dias','fracao_ar_livre_validos','tendencia_comparavel']:
        fig,ax=plt.subplots(figsize=(8,4));ax.hist(x[c].dropna(),bins=30);ax.set_title(c.replace('_',' '));ax.set_ylabel('assinantes')
        fig.tight_layout();fig.savefig(OUT/(c+'.png'),dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(11,9));im=ax.imshow(corr,vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(corr)),corr.columns,rotation=90);ax.set_yticks(range(len(corr)),corr.index);fig.colorbar(im,ax=ax);fig.tight_layout();fig.savefig(OUT/'correlacao.png',dpi=150);plt.close(fig)
    print('coorte final:',len(a),'esperado: 14319; divergência:',len(a)-14319)
    print(desc.to_string());print(pares.to_string(index=False))
    # Leitura baseada em resultados calculados, sem afirmações antecipadas.
    linhas=['# Resultados da EDA de assinantes','',f'Base: {len(a)} assinantes.','']
    for c in ['faixa_idade','regiao','plano_historico','canal_aquisicao','tema_objetivo','relogio_conectado']:
        v=prof[prof.dimensao.eq(c)].sort_values('pct',ascending=False)
        if len(v):
            z=v.iloc[0];linhas += [f'![{c}]({c}.png)',f'Categoria mais frequente: {z.categoria} ({z.pct:.1f}% da coorte). Inclui ausências.','']
    for c in ['treinos_validos','minutos_validos','tempo_assinatura_dias','fracao_ar_livre_validos','tendencia_comparavel']:
        z=desc.loc[c];linhas += [f'![{c}]({c}.png)',f'Mediana {z["50%"]:.2f}; p95 {z["95%"]:.2f}; ausentes {int(z.ausentes)}. Interpretar apenas a população observada.','']
    linhas += ['![Correlação](correlacao.png)',f'{len(pares)} pares com |Spearman| >= 0,85; consultar redundancias.csv e n de pares antes de selecionar variáveis.','']
    (OUT/'resultados.md').write_text('\n'.join(linhas),encoding='utf-8')
if __name__=='__main__':
    executar()
