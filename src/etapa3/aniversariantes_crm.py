"""Etapa 3 · aniversariantes do plano anual em novembro e dezembro/2026 por persona, para dimensionar o CRM.

Regra do aniversário igual à das etapas 2 e 3 (mês de início da assinatura), conferida contra setembro:
96 · 171 · 170 · 277 · 3 aniversariantes nos clusters C0 a C4, como em saidas/etapa3/churn_por_oportunidade_renovacao.csv.
Base: assinantes da coorte de 01/09/2026 que seguiam ativos em 30/09 (sem saída em setembro), plano anual e início antes de 2026.
Não inclui quem assinou depois de 01/09. Lê dados/processados/coorte_setembro_clusters.csv (src/etapa2/kmeans_reproducao.py).
Execução: python src/etapa3/aniversariantes_crm.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PERSONA = {3: 'Anuais Desconectados', 2: 'Ocasionais ao Ar Livre', 4: 'Recém-chegados em Formação',
           1: 'Ativos Estáveis', 0: 'Ativos Estáveis'}
ORDEM = ['Anuais Desconectados', 'Ocasionais ao Ar Livre', 'Recém-chegados em Formação', 'Ativos Estáveis']
TETO_CS, TETO_WHATS = 300, 1500

co = pd.read_csv(ROOT / 'dados/processados/coorte_setembro_clusters.csv')
a = pd.read_csv(ROOT / 'dados/brutos/assinaturas.csv', dtype=str, keep_default_na=False)
a = a[a.plano_atual.isin(['mensal', 'anual'])].sort_values('inicio').groupby('user_id').tail(1).set_index('user_id')
co['inicio'] = pd.to_datetime(co.user_id.map(a.inicio))
co['renovacao_desligada_0110'] = co.user_id.map(a.renovacao_automatica).eq('nao')
co['persona'] = co.cluster_id.map(PERSONA)

anual = co[(co.plano_atual == 'anual') & (co.inicio.dt.year < 2026)]
setembro = anual[anual.inicio.dt.month == 9]
taxa_set = setembro.groupby('persona').churn_setembro.agg(['sum', 'size'])
taxa_set['taxa'] = taxa_set['sum'] / taxa_set['size']
print('conferência setembro por cluster:', setembro.groupby('cluster_id').size().to_dict())

ativos = anual[anual.churn_setembro == 0]
linhas = []
for mes, nome in [(11, 'novembro'), (12, 'dezembro')]:
    m = ativos[ativos.inicio.dt.month == mes]
    for p in ORDEM:
        x = m[m.persona == p]
        t = taxa_set.loc[p, 'taxa'] if p in taxa_set.index else float('nan')
        linhas.append({'mes': nome, 'persona': p, 'aniversariantes': len(x),
                       'renovacao_ja_desligada_em_0110': int(x.renovacao_desligada_0110.sum()),
                       'taxa_nao_renovacao_setembro_pct': round(t * 100, 1),
                       'saidas_estimadas_se_repetir_setembro': round(len(x) * t)})
tab = pd.DataFrame(linhas)
out = ROOT / 'saidas/etapa3/aniversariantes_nov_dez_por_persona.csv'
tab.to_csv(out, index=False)
print(tab.to_string(index=False))
print(f'teto do CS: {TETO_CS}/mês · teto do WhatsApp: {TETO_WHATS}/mês')
print('salvo', out.relative_to(ROOT))
