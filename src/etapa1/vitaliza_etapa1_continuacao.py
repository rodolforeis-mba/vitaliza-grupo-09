"""Vitaliza - etapa 1. Não modifica arquivos de dados originais.
Cria artefatos derivados desidentificados e validações numéricas.
Treinos Parquet ficam pendentes se não houver mecanismo de leitura disponível.
"""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from regras import contas_teste, assinantes_pagantes, marcar_pagamentos_duplicados

B=Path(__file__).resolve().parents[2] / 'dados/brutos'
O=Path(__file__).resolve().parents[2] / 'dados/processados' / 'etapa1';O.mkdir(parents=True,exist_ok=True)
CUT=pd.Timestamp('2026-10-01')
OBS=pd.Timestamp('2026-09-01')

def localtime(s):
    s=s.astype('string'); z=s.str.endswith('Z',na=False)
    d=pd.to_datetime(s.str.replace('Z','',regex=False),errors='coerce',format='mixed')
    return d-pd.to_timedelta(z.astype(int)*3,unit='h')

def read(name):return pd.read_csv(B/name,dtype='string',keep_default_na=False)

def numeric(s):return pd.to_numeric(s,errors='coerce')

def dump(name,frame):
    frame.to_csv(O/name,index=False)

u=read('usuarios.csv');a=read('assinaturas.csv');ev=read('eventos_assinatura.csv');pay=read('pagamentos.csv'); m=read('uso_mensal.csv');on=read('onboarding.csv');feed=read('feed_posts.csv');tickets=read('tickets_suporte.csv');survey=read('pesquisa_saida.csv');campaign=read('campanha_ago26.csv'); friends=read('amizades.csv')
metrics={}; metric=lambda k,v:metrics.update({k:v})
# Qualidade, conferir a cardinalidade e ausência de órfãos.
metric('arquivos_csv', {n:len(x) for n,x in [('usuarios.csv',u),('assinaturas.csv',a),('eventos_assinatura.csv',ev),('pagamentos.csv',pay),('uso_mensal.csv',m),('onboarding.csv',on),('feed_posts.csv',feed),('tickets_suporte.csv',tickets),('pesquisa_saida.csv',survey),('campanha_ago26.csv',campaign),('amizades.csv',friends)]})
metric('total_linhas_csv',sum(metrics['arquivos_csv'].values()))
metric('usuarios_assinaturas_duplicados',int(a.duplicated('user_id').sum()))
metric('feed_posts_id_duplicados',int(feed.duplicated('post_id').sum()))
metric('amizades_pares_duplicados',int(friends.duplicated(['seguidor_id','seguido_id']).sum()))
metric('eventos_sem_id_de_assinatura',True)
metric('eventos_tipos',ev.evento.value_counts().to_dict())

# Conta: transformação derivada sem identificar e-mail, nome, textos livres ou CEP.
accounts=u[['user_id','data_cadastro','data_nascimento','sexo','sistema','canal_aquisicao','relogio_conectado']].copy()
accounts['sistema_normalizado']=u.sistema.str.strip().str.lower()
metric('usuarios_sistema_normalizados',int((accounts.sistema!=accounts.sistema_normalizado).sum()))
accounts['sexo_normalizado']=u.sexo.str.strip().str.lower().replace({'f':'feminino','m':'masculino'})
accounts['idade_em_2026_09_01']=np.floor((OBS-pd.to_datetime(u.data_nascimento,errors='coerce')).dt.days/365.2425).astype('Int64')
accounts['idade_invalida']=accounts['idade_em_2026_09_01'].notna() & ~accounts['idade_em_2026_09_01'].between(0,115)
metric('idades_invalidas_0_115',int(accounts.idade_invalida.sum()))

# Assinantes e coorte temporal: a cópia de 01/10 é usada apenas para datas estáveis de início/fim,
# e a coorte precisará de validação final nos eventos, pois o status está sobrescrito.
a['inicio_dt']=pd.to_datetime(a.inicio,errors='coerce');a['fim_dt']=pd.to_datetime(a.data_fim,errors='coerce')
a['conta_teste']=a.user_id.isin(contas_teste(u))
metric('contas_teste_dominio',len(contas_teste(u)))
metric('assinaturas_contas_teste',int(a.conta_teste.sum()))
a['pagante']=assinantes_pagantes(a,u)
a['elegivel_set_01']=a.pagante & a.inicio_dt.lt(OBS)&(a.fim_dt.isna()|a.fim_dt.ge(OBS))
a['ativo_set_30_estimativa']=a.pagante & a.inicio_dt.lt(CUT) & (a.fim_dt.isna()|a.fim_dt.ge(CUT))
metric('assinaturas_pagantes_corte_snapshot',int(a.ativo_set_30_estimativa.sum()))
metric('assinaturas_elegiveis_01_set_estimativa',int(a.elegivel_set_01.sum()))
metric('cortesia_total',int(a.plano_atual.eq('cortesia').sum()))
metric('assinaturas_terminaram_durante_set',int((a.elegivel_set_01 & a.fim_dt.ge(OBS)&a.fim_dt.lt(CUT)).sum()))
metric('pagantes_user_id_unicos_no_corte',int(a.loc[a.ativo_set_30_estimativa,'user_id'].nunique()))

# Eventos com horário local. Somente flags e agregados; logs não são deduplicados automaticamente.
ev['data_local']=localtime(ev.data_hora)
ev['mes_local']=ev.data_local.dt.to_period('M').astype('string')
metric('eventos_data_invalidos',int(ev.data_local.isna().sum()))
metric('eventos_apos_corte_local',int(ev.data_local.ge(CUT).sum()))
metric('eventos_setembro_por_tipo',ev.loc[ev.mes_local=='2026-09','evento'].value_counts().to_dict())
metric('eventos_usuarios_sem_assinatura',int((~ev.user_id.isin(a.user_id)).sum()))
metric('eventos_expiracao_set_usuarios_unicos',int(ev.loc[(ev.mes_local=='2026-09') & (ev.evento=='assinatura_expirada'),'user_id'].nunique()))
metric('eventos_expiracao_set_linhas',int(((ev.mes_local=='2026-09') & (ev.evento=='assinatura_expirada')).sum()))
# Confronto: eventos de expiração em set vs data_fim em set; discrepâncias preservadas para investigar
exp_users=set(ev.loc[(ev.mes_local=='2026-09') & (ev.evento=='assinatura_expirada'),'user_id'])
ended_users=set(a.loc[a.fim_dt.ge(OBS)&a.fim_dt.lt(CUT),'user_id'])
metric('fins_set_assinaturas_usuarios',len(ended_users));metric('expiracao_evento_sem_fim_snapshot_set',len(exp_users-ended_users));metric('fim_snapshot_sem_evento_expiracao_set',len(ended_users-exp_users))

# Pagamentos: converter valores, preservar status e número tentativa, marcar suspeita de reapresentação.
pay['data_local']=localtime(pay.data_hora)
pay['mes_local']=pay.data_local.dt.to_period('M').astype('string')
pay['valor_texto_normalizado']=pay.valor.str.replace('R$','',regex=False).str.replace(' ','',regex=False).str.replace(',','.',regex=False)
pay['valor_centavos']=np.rint(numeric(pay.valor_texto_normalizado)*100).astype('Int64')
metric('pagamentos_valores_invalidos',int(pay.valor_centavos.isna().sum()))
metric('pagamentos_status_totais',pay.status.value_counts().to_dict())
metric('pagamentos_setembro_por_status', {str(s): {'qtd':len(g),'soma_centavos':int(g.valor_centavos.sum())} for s,g in pay.loc[pay.mes_local=='2026-09'].groupby('status')})
# Candidatos de aprovações duplicadas: coincidência exata no instante local, conta, método e valor.
# Diferente de duas cobranças legítimas do mesmo cliente no mesmo mês.
ap=pay.status.eq('aprovado')
pay['duplicacao_aprovada_exata']=marcar_pagamentos_duplicados(pay)
pay['conta_teste']=pay.user_id.isin(contas_teste(u))
pay['elegivel_receita']=ap & ~pay.duplicacao_aprovada_exata & ~pay.conta_teste & pay.valor_centavos.notna() & pay.data_local.lt(CUT)
metric('aprovacoes_duplicadas_historico',int(pay.duplicacao_aprovada_exata.sum()))
metric('valor_duplicado_historico_centavos',int(pay.loc[pay.duplicacao_aprovada_exata,'valor_centavos'].sum()))
metric('aprovacoes_elegiveis_receita_historico',int(pay.elegivel_receita.sum()))
metric('pagamentos_contas_teste',int(pay.conta_teste.sum()))
# Flags preservadas em saída local, não versionada.
dump('pagamentos_tratados.csv',pay)
mensal=pay.assign(aprovado=ap, bruto_elegivel_centavos=pay.valor_centavos.where(pay.elegivel_receita,0), duplicado_centavos=pay.valor_centavos.where(pay.duplicacao_aprovada_exata,0)).groupby('mes_local').agg(linhas=('status','size'),aprovacoes=('aprovado','sum'),duplicadas=('duplicacao_aprovada_exata','sum'),valor_duplicado_centavos=('duplicado_centavos','sum'),aprovacoes_elegiveis=('elegivel_receita','sum'),receita_bruta_centavos=('bruto_elegivel_centavos','sum')).reset_index()
dump('receita_mensal_sem_duplicidades.csv',mensal)
sep=pay.mes_local.eq('2026-09')
metric('set_aprovacoes_duplicadas_exatas',int((sep&pay.duplicacao_aprovada_exata).sum()))
metric('set_valor_duplicado_centavos',int(pay.loc[sep&pay.duplicacao_aprovada_exata,'valor_centavos'].sum()))
metric('set_bruto_unico_centavos',int(pay.loc[sep&pay.elegivel_receita,'valor_centavos'].sum()))
metric('pagamentos_repeticoes_aprovadas_mes_valor',int(pay.loc[ap].duplicated(['user_id','mes_local','valor_centavos']).sum()))
# Preservar todas as linhas; excluir apenas cópias técnicas marcadas dos cálculos de receita.
# Agrupar tentativa e estorno sem imputar regra de competência.
# Uso: preparar julho e agosto, com coluna de presença, sem imputar falta histórica como 0.
for c in ['atividades','atividades_ar_livre','atividades_video','minutos','dias_ativos','sessoes_app']:
 m[c]=numeric(m[c])
metric('uso_duplicacao_user_mes',int(m.duplicated(['user_id','mes']).sum()))
metric('uso_setembro_registros',int((m.mes=='2026-09').sum()))
metric('uso_2025_jan_sem_zero',int(((m.mes=='2025-01') & m.minutos.eq(0)).sum()))
metric('uso_2026_jan_zero',int(((m.mes=='2026-01') & m.minutos.eq(0)).sum()))

# Coorte completa (antes de setembro); dados comportamentais somente até agosto.
cohort=a.loc[a.elegivel_set_01,['user_id','assinatura_id','plano_atual','canal_cobranca','inicio_dt','fim_dt']].copy()
cohort['tempo_assinatura_dias_ate_setembro']=(OBS-cohort.inicio_dt).dt.days
cohort['churn_setembro_snapshot_provisorio']=cohort.fim_dt.ge(OBS)&cohort.fim_dt.lt(CUT)
cohort=cohort.merge(accounts[['user_id','sistema_normalizado','sexo_normalizado','idade_em_2026_09_01','idade_invalida']],on='user_id',how='left',validate='one_to_one')
for mon,label in [('2026-07','jul'),('2026-08','ago')]:
 x=m.loc[m.mes==mon,['user_id','atividades','atividades_ar_livre','atividades_video','minutos','dias_ativos','sessoes_app']].copy()
 x=x.rename(columns={c:f'{c}_{label}' for c in x.columns if c!='user_id'})
 x[f'registro_uso_{label}']=True
 cohort=cohort.merge(x,on='user_id',how='left',validate='one_to_one')
 cohort[f'registro_uso_{label}']=cohort[f'registro_uso_{label}'].fillna(False).astype(bool)
metric('coorte_linhas',len(cohort));metric('coorte_user_id_duplicados',int(cohort.duplicated('user_id').sum()))
metric('coorte_churn_snapshot_provisorio',int(cohort.churn_setembro_snapshot_provisorio.sum()))
metric('coorte_sem_linha_uso_julho',int((~cohort.registro_uso_jul).sum()))
metric('coorte_sem_linha_uso_agosto',int((~cohort.registro_uso_ago).sum()))
metric('coorte_sem_ambas_linhas',int((~cohort.registro_uso_jul & ~cohort.registro_uso_ago).sum()))
metric('coorte_treino_zero_agosto_com_linha',int((cohort.registro_uso_ago & cohort.atividades_ago.eq(0)).sum()))
# Identificadores pseudônimos mantidos somente nas tabelas locais, não publicar no Git.
dump('coorte_setembro_pre_kmeans.csv',cohort)
# Salvaguarda: evitar expor dados individuais na análise agregada compartilhada.
(O/'indicadores_auditoria.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2,default=str))
print(json.dumps({k:metrics[k] for k in ['total_linhas_csv','assinaturas_pagantes_corte_snapshot','assinaturas_elegiveis_01_set_estimativa','assinaturas_terminaram_durante_set','eventos_expiracao_set_linhas','expiracao_evento_sem_fim_snapshot_set','fim_snapshot_sem_evento_expiracao_set','coorte_linhas','coorte_churn_snapshot_provisorio','coorte_sem_linha_uso_julho','coorte_sem_linha_uso_agosto','coorte_sem_ambas_linhas','pagamentos_setembro_por_status','pagamentos_repeticoes_aprovadas_mes_valor','set_aprovacoes_duplicadas_exatas','set_valor_duplicado_centavos','set_bruto_unico_centavos']},ensure_ascii=False,indent=2))