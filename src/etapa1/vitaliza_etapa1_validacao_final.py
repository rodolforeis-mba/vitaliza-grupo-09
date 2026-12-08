"""Etapa 1 Vitaliza: validações adicionais, sem modificar fontes brutas.
Execução: python src/etapa1/vitaliza_etapa1_continuacao.py && python src/etapa1/vitaliza_etapa1_validacao_final.py
"""
from pathlib import Path
import pandas as pd, numpy as np, json
from regras import contas_teste, marcar_pagamentos_duplicados
B=Path(__file__).resolve().parents[2] / 'dados/brutos';O=Path(__file__).resolve().parents[2] / 'dados/processados' / 'etapa1';O.mkdir(parents=True,exist_ok=True)
OBS=pd.Timestamp('2026-09-01');CUT=pd.Timestamp('2026-10-01')
co=pd.read_csv(O/'coorte_setembro_pre_kmeans.csv',dtype={'user_id':'string','assinatura_id':'string'})
metrics=json.loads((O/'indicadores_auditoria.json').read_text())
zeros={}
for label in ('jul','ago'):
    presence=f'registro_uso_{label}'
    co[presence]=co[presence].astype(str).str.lower().eq('true')
    cols=[f'{x}_{label}' for x in ['atividades','atividades_ar_livre','atividades_video','minutos','dias_ativos','sessoes_app']]
    absent=(~co[presence])
    zeros[label]={'ausencias_antes':int(absent.sum()),'campos_para_zero':cols}
    for col in cols:
        co[col]=pd.to_numeric(co[col],errors='coerce')
        co[col]=co[col].fillna(0) # decisão usuário: ausência observada = 0 na modelagem
    co[f'uso_ausente_convertido_zero_{label}']=absent
    zeros[label]['zeros_atividades_apos']=int(co[f'atividades_{label}'].eq(0).sum())
    zeros[label]['zeros_minutos_apos']=int(co[f'minutos_{label}'].eq(0).sum())
    zeros[label]['valores_nao_finitos']=int((~np.isfinite(co[cols].to_numpy(dtype=float))).sum())

# Verificar o vínculo de fim no snapshot com evento de expiração por data calendário Brasil.
def localtime(s):
    s=s.astype('string'); z=s.str.endswith('Z',na=False)
    d=pd.to_datetime(s.str.replace('Z','',regex=False),errors='coerce',format='mixed')
    return d-pd.to_timedelta(z.astype(int)*3,unit='h')
a=pd.read_csv(B/'assinaturas.csv',dtype='string'); e=pd.read_csv(B/'eventos_assinatura.csv',dtype='string')
a['fim_dt']=pd.to_datetime(a['data_fim'],errors='coerce')
e['horario_br']=localtime(e['data_hora']); exp=e[e.evento=='assinatura_expirada'].copy()
exp['data_evento']=exp.horario_br.dt.normalize()
test_ids=contas_teste(pd.read_csv(B/'usuarios.csv',dtype='string'))
sep_end=a[~a.user_id.isin(test_ids) & a.fim_dt.between(OBS,CUT-pd.Timedelta(days=1))].copy()
exp_sep=exp[~exp.user_id.isin(test_ids) & (exp.horario_br>=OBS)&(exp.horario_br<CUT)].copy()
joined=sep_end[['user_id','assinatura_id','fim_dt']].merge(exp_sep[['user_id','data_evento']],how='left',on='user_id',indicator=True)
# Compare users not just presence but exact date; multiple events for same user can multiply joins.
matching=joined['fim_dt'].eq(joined['data_evento'])
historical={
 'fins_setembro_total':len(sep_end),
 'eventos_expiracao_setembro_total':len(exp_sep),
 'fins_com_evento_correspondente_mesmo_dia':int(joined.loc[matching,'assinatura_id'].nunique()),
 'fins_sem_evento_mesmo_dia':int(len(sep_end)-joined.loc[matching,'assinatura_id'].nunique()),
 'usuarios_com_multiplas_assinaturas_historicas':int(a.user_id.value_counts().gt(1).sum()),
 'eventos_sem_assinatura_id':True,
 'historico_inicia_2024_07_01':True,
 'fim_status_nao_usado_para_coorte':True
}
# Checagem de política de receita; não inferir alíquotas de diferença entre valores apresentados na aula.
p=pd.read_csv(B/'pagamentos.csv',dtype='string')
p['data_local']=localtime(p.data_hora);p['centavos']=pd.to_numeric(p.valor.str.replace('R$','',regex=False).str.replace(' ','',regex=False).str.replace(',','.',regex=False),errors='coerce').mul(100).round().astype('Int64')
ap=p[p.status.eq('aprovado')].copy()
ap['duplicado_candidato']=marcar_pagamentos_duplicados(ap,valor_col='centavos')
ap['conta_teste']=ap.user_id.isin(test_ids)
sep=ap[ap.data_local.between(OBS,CUT, inclusive='left')]
fin={
 'aprovacoes_duplicadas_historico':int(ap.duplicado_candidato.sum()),
 'set_aprovacoes_total_centavos':int(sep.centavos.sum()),
 'set_aprovacoes_duplicadas_candidatas':int(sep.duplicado_candidato.sum()),
 'set_bruto_sem_repeticoes_exatas_centavos':int(sep.loc[~sep.duplicado_candidato & ~sep.conta_teste,'centavos'].sum()),
 'set_liquido_oficial_referencia_centavos':43644200,
 'diferenca_para_liquido_referencia_centavos':int(sep.loc[~sep.duplicado_candidato & ~sep.conta_teste,'centavos'].sum()-43644200),
 'liquido_recalculado_por_taxas':False,
 'observacao':'Valores de taxas por canal e regra de competência não acessíveis para reprodução; diferença não é taxa inferida.'
}
# Arquivo derivado de clientes pseudonimizados, exclui idade inadequada e data_fim pós-observação da matriz de atributos.
# Desfecho fica separado, e não deve ser passado ao algoritmo KMeans.
co['idade_invalida']=co['idade_invalida'].astype(str).str.lower().eq('true')
co.loc[co['idade_invalida'],'idade_em_2026_09_01']=np.nan
co['idade_em_2026_09_01']=pd.to_numeric(co['idade_em_2026_09_01'],errors='coerce')
# Mantém variáveis úteis pré-setembro e flags, NÃO inclui evento de churn em conjunto de features.
feature_cols=['user_id','assinatura_id','plano_atual','canal_cobranca','tempo_assinatura_dias_ate_setembro','sistema_normalizado','sexo_normalizado','idade_em_2026_09_01','idade_invalida']
for label in ('jul','ago'):
    feature_cols+= [f'atividades_{label}',f'atividades_ar_livre_{label}',f'atividades_video_{label}',f'minutos_{label}',f'dias_ativos_{label}',f'sessoes_app_{label}',f'uso_ausente_convertido_zero_{label}']
co[feature_cols].to_csv(O/'coorte_atributos_etapa1.csv',index=False)
co[['user_id','assinatura_id','churn_setembro_snapshot_provisorio']].to_csv(O/'desfechos_validacao_setembro.csv',index=False)
metrics.update({'imputacao_zero_aprovada':zeros,'validacao_historica_adicional':historical,'reconciliacao_financeira_adicional':fin,'base_atributos_colunas':feature_cols,'base_atributos_linhas':len(co)})
(O/'validacoes_etapa1_aprovadas.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2,default=str))
print(json.dumps({'imputacao_zero':zeros,'historico':historical,'financeiro':fin,'base_atributos_linhas':len(co)},ensure_ascii=False,indent=2))