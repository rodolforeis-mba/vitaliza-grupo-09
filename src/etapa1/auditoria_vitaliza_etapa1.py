from pathlib import Path
import pandas as pd, json, numpy as np
from regras import contas_teste, assinantes_pagantes
base=Path(__file__).resolve().parents[2] / 'dados/brutos'
keys={'usuarios.csv':'user_id','assinaturas.csv':'assinatura_id','onboarding.csv':'onboarding_id','uso_mensal.csv':None,'eventos_assinatura.csv':None,'pagamentos.csv':'pagamento_id','amizades.csv':None,'campanha_ago26.csv':'user_id','tickets_suporte.csv':'ticket_id','pesquisa_saida.csv':'resposta_id'}
records={}; dfs={}
for filename,key in keys.items():
 p=base/filename
 df=pd.read_csv(p,dtype=str,keep_default_na=False)
 dfs[filename]=df
 empt={c:int(df[c].astype(str).str.strip().eq('').sum()) for c in df.columns}
 records[filename]={'linhas':len(df),'colunas':len(df.columns),'usuarios_unicos':int(df.user_id.nunique()) if 'user_id' in df else None,'duplicadas_exatas':int(df.duplicated().sum()),'chave':key,'chave_vazia':int((df[key]=='').sum()) if key else None,'chave_duplicada':int(df.duplicated(key).sum()) if key else None,'top_vazios':sorted([(k,v) for k,v in empt.items() if v>0],key=lambda t:-t[1])[:10]}
 if filename=='uso_mensal.csv': records[filename]['user_mes_duplicados']=int(df.duplicated(['user_id','mes']).sum())
 if filename=='amizades.csv':records[filename]['pares_duplicados']=int(df.duplicated(['seguidor_id','seguido_id']).sum())
 if filename=='eventos_assinatura.csv':records[filename]['eventos']=df.evento.value_counts().to_dict()
 if filename=='pagamentos.csv':records[filename]['status']=df.status.value_counts().to_dict()
 if filename=='assinaturas.csv':records[filename]['planos']=df.plano_atual.value_counts().to_dict();records[filename]['status']=df.status_atual.value_counts().to_dict()
 if filename=='usuarios.csv':records[filename]['sistema']=df.sistema.value_counts().to_dict()
 if filename=='onboarding.csv':records[filename]['dias_vazio']=int(df.dias_por_semana.str.strip().eq('').sum())
 if filename=='uso_mensal.csv':records[filename]['meses']=df.mes.value_counts().sort_index().to_dict();records[filename]['zero_minutos']=int(pd.to_numeric(df.minutos,errors='coerce').eq(0).sum())
# relationships
users=set(dfs['usuarios.csv'].user_id)
for name,df in dfs.items():
 if 'user_id' in df:
  ids=set(df.user_id); records[name]['orfaos_user_id']=len(ids-users)
# timestamp representation
for name in ('eventos_assinatura.csv','pagamentos.csv'):
 df=dfs[name];records[name]['utc_z']=int(df.data_hora.str.endswith('Z').sum());records[name]['sem_z']=int((~df.data_hora.str.endswith('Z')).sum())
# quality anomaly
u=dfs['usuarios.csv'];a=dfs['assinaturas.csv'];p=dfs['pagamentos.csv'];o=dfs['onboarding.csv'];m=dfs['uso_mensal.csv']
records['usuarios.csv']['cep_dois_digitos']=int(u.cep_prefixo.str.fullmatch(r'\d{2}').sum())
records['usuarios.csv']['data_nascimento_vazia']=int(u.data_nascimento.eq('').sum())
records['usuarios.csv']['contas_teste_dominio']=len(contas_teste(u))
records['assinaturas.csv']['cortesia']=int(a.plano_atual.eq('cortesia').sum())
records['onboarding.csv']['objetivo_vazio']=int(o.objetivo_texto.str.strip().eq('').sum())
records['pagamentos.csv']['formato_reais']=int(p.valor.str.contains('R$',regex=False).sum())
records['pagamentos.csv']['negativos']=int(p.valor.str.contains(r'^\s*-|^\s*R\$\s*-',regex=True).sum())
records['eventos_assinatura.csv']['plano_vazio']=int(dfs['eventos_assinatura.csv'].plano.eq('').sum())
# audit churn baseline approximate snapshot vs events divergence
records['assinaturas.csv']['atividades_snapshot']=int(a.status_atual.eq('ativa').sum())
# counts active by simple dates NOT official validation
starts=pd.to_datetime(a.inicio,errors='coerce'); ends=pd.to_datetime(a.data_fim,errors='coerce');eligible=assinantes_pagantes(a,u) & (starts<=pd.Timestamp('2026-09-30')) & (ends.isna() | (ends>pd.Timestamp('2026-09-30')))
records['assinaturas.csv']['data_fim_apos_corte_estimativa_nao_validada']=int(eligible.sum())
# validate alignment uso 2025 absent 2026 zero
records['uso_mensal.csv']['jan_2025_zero']=int(((m.mes=='2025-01')&(m.minutos=='0')).sum())
records['uso_mensal.csv']['jan_2026_zero']=int(((m.mes=='2026-01')&(m.minutos=='0')).sum())
# payments normalizing currency and checking statuses for september transaction aggregate no competence/dedup
pv=p.valor.str.replace('R$','',regex=False).str.replace(' ','',regex=False).str.replace(',','.',regex=False).str.strip()
num=pd.to_numeric(pv,errors='coerce'); records['pagamentos.csv']['valor_nao_parseavel']=int(num.isna().sum())
# timezone Brazilian: UTC ending Z shift 3 hours; site local no shift, only date bound
raw=p.data_hora; parsed=pd.to_datetime(raw.str.replace('Z','',regex=False),errors='coerce'); local=parsed-pd.to_timedelta(raw.str.endswith('Z').astype(int)*3,unit='h')
sep=(local>=pd.Timestamp('2026-09-01'))&(local<pd.Timestamp('2026-10-01'))
# Inventário bruto: soma por status sem retirar repetições técnicas; a receita oficial está em src/validacao/recalculo_valores.py.
records['pagamentos.csv']['set2026_por_status_observacao']='inventario bruto, sem deduplicar; nao usar como receita'
records['pagamentos.csv']['set2026_por_status']={status:{'n':int((sep&(p.status==status)).sum()),'valor':round(float(num[sep&(p.status==status)].sum()),2)} for status in sorted(p.status.unique())}
out=Path(__file__).resolve().parents[2] / 'dados/processados' / 'etapa1'
out.mkdir(parents=True,exist_ok=True)
(out/'auditoria_vitaliza_etapa1.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
for n,r in records.items(): print('\n',n, 'linhas',r['linhas'],'dup',r['duplicadas_exatas'],'keydup',r['chave_duplicada'],'orfãos',r.get('orfaos_user_id'),'empty',r['top_vazios'][:4])
print('\nOTHER',records['assinaturas.csv']['planos'],records['assinaturas.csv']['data_fim_apos_corte_estimativa_nao_validada'],records['pagamentos.csv']['set2026_por_status'])