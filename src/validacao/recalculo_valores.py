"""Validação · recalcula, a partir de dados/brutos/, os números de base e de receita usados no case
e confere cada um contra a fonte oficial (enunciado, dicionário) ou contra o valor publicado pelo grupo.

Também valida chaves e relações entre os arquivos usados (assinaturas, eventos, pagamentos, campanha,
pesquisa de saída) antes de qualquer junção.

Regras (ver decisoes.md):
- pagante = plano mensal ou anual, excluindo contas de teste pelo domínio de e-mail; ativo numa data D = início antes de D e
  sem fim antes de D (quem termina no próprio dia D ainda conta como ativo em D);
- churn mensal = perdas no mês / ativos no início do mês (definição do enunciado);
- horários das lojas (terminados em Z) convertidos para Brasília (UTC−3); site já está em Brasília;
- receita líquida = cobrança aprovada × (1 − taxa do canal), com as taxas da seção 03 do enunciado,
  em Decimal e arredondada só no total.

Saídas só agregadas em saidas/validacao/. Não altera dados/brutos/.
Execução: python src/validacao/recalculo_valores.py
"""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pandas as pd
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'etapa1'))
from regras import contas_teste, assinantes_pagantes, marcar_pagamentos_duplicados

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT = ROOT / 'dados/brutos', ROOT / 'saidas/validacao'
LOJA = {'app_store', 'google_play'}
# Seção 03 do enunciado: lojas ficam com 15%; cartão 3,5%; Pix Automático 0,99%.
TAXA = {'app_store': Decimal('0.15'), 'google_play': Decimal('0.15'),
        'cartao': Decimal('0.035'), 'pix_automatico': Decimal('0.0099')}

linhas = []  # (bloco, indicador, referência, fonte da referência, recalculado, tolerância)


def conf(bloco, indicador, referencia, fonte, recalculado, tol=0):
    linhas.append((bloco, indicador, referencia, fonte, recalculado, tol))


def ler(nome):
    df = pd.read_csv(RAW / nome, dtype=str, keep_default_na=False)
    print(f'{nome}: {len(df):,} linhas')
    return df


def brasilia(txt):
    """Horário das lojas (com Z) para Brasília; horário do site mantido."""
    dt = pd.to_datetime(txt.str.replace('Z', '', regex=False).str.replace('T', ' ', regex=False))
    return dt - pd.to_timedelta(txt.str.endswith('Z').astype(int) * 3, unit='h')


# ---------------------------------------------------------------- leitura
a = ler('assinaturas.csv')
e = ler('eventos_assinatura.csv')
p = ler('pagamentos.csv')
c = ler('campanha_ago26.csv')
q = ler('pesquisa_saida.csv')
u = ler('usuarios.csv')

a['ini'] = pd.to_datetime(a.inicio)
a['fim'] = pd.to_datetime(a.data_fim.replace('', None))
pag = a[assinantes_pagantes(a,u)].copy()
print(f'assinaturas pagantes (sem contas de teste e sem planos não pagantes): {len(a):,} → {len(pag):,} (−{len(a) - len(pag)} contas de teste ou planos não pagantes)')


def ativos(d):
    d = pd.Timestamp(d)
    return pag[(pag.ini < d) & (pag.fim.isna() | (pag.fim >= d))]


# ---------------------------------------------------------------- 1. chaves e relações
chaves = []


def chave(arquivo, teste, valor, esperado):
    chaves.append((arquivo, teste, valor, esperado, 'ok' if valor == esperado else 'divergente'))


usuarios = set(u.user_id)
chave('usuarios.csv', 'user_id repetido', int(u.user_id.duplicated().sum()), 0)
chave('assinaturas.csv', 'assinatura_id repetido', int(a.assinatura_id.duplicated().sum()), 0)
chave('assinaturas.csv', 'user_id com mais de uma assinatura', int(a.user_id.duplicated().sum()), 0)
chave('pagamentos.csv', 'pagamento_id repetido', int(p.pagamento_id.duplicated().sum()), 0)
chave('campanha_ago26.csv', 'user_id repetido', int(c.user_id.duplicated().sum()), 0)
chave('pesquisa_saida.csv', 'resposta_id repetido', int(q.resposta_id.duplicated().sum()), 0)
for nome, df in [('assinaturas.csv', a), ('eventos_assinatura.csv', e), ('pagamentos.csv', p),
                 ('campanha_ago26.csv', c), ('pesquisa_saida.csv', q)]:
    chave(nome, 'user_id sem conta em usuarios.csv', len(set(df.user_id) - usuarios), 0)
assinantes = set(a.user_id)
chave('eventos_assinatura.csv', 'user_id de evento com plano preenchido sem assinatura',
      len(set(e.loc[e.plano != '', 'user_id']) - assinantes), 0)
# Desligar a renovação durante o teste grátis gera evento sem plano e sem assinatura (decisoes.md 29/10: 6.734 vazios).
teste = e[(e.evento == 'renovacao_automatica_desligada') & (e.plano == '')]
chave('eventos_assinatura.csv', 'renovação desligada sem plano (no teste grátis) de conta que depois assinou',
      int(teste.user_id.isin(assinantes).sum()), 0)
chave('eventos_assinatura.csv', 'renovação desligada sem plano de conta sem trial_iniciado',
      len(set(teste.user_id) - set(e.loc[e.evento == 'trial_iniciado', 'user_id'])), 0)
chave('pagamentos.csv', 'user_id sem assinatura', len(set(p.user_id) - assinantes), 0)
chave('campanha_ago26.csv', 'user_id sem assinatura', len(set(c.user_id) - assinantes), 0)
chave('pesquisa_saida.csv', 'user_id sem assinatura', len(set(q.user_id) - assinantes), 0)
cortesia = set(a.loc[a.plano_atual == 'cortesia', 'user_id'])
chave('pagamentos.csv', 'cortesias com cobrança', len(cortesia & set(p.user_id)), 0)

# fim de assinatura × evento assinatura_expirada no mesmo dia de Brasília (todos os fins com evento no log)
e['dia'] = brasilia(e.data_hora).dt.normalize()
exp = e[e.evento == 'assinatura_expirada'][['user_id', 'dia']]
fins = a[a.fim.notna() & (a.fim >= '2024-07-01')][['user_id', 'fim']]
j = fins.merge(exp, on='user_id', how='left')
print(f'junção fins × assinatura_expirada: {len(fins):,} fins → {len(j):,} linhas')
casam = j[j.dia == j.fim].user_id.nunique()
chave('assinaturas.csv × eventos', 'fim desde 01/07/2024 sem assinatura_expirada no mesmo dia', len(fins) - casam, 0)
chave('assinaturas.csv × eventos', 'assinatura_expirada sem fim em assinaturas.csv',
      len(set(exp.user_id) - set(fins.user_id)), 0)

# canal do retrato × canal do último evento antes do fim (ou do corte)
ult = e[e.evento.isin(['assinatura_iniciada', 'renovacao'])].sort_values('dia').groupby('user_id').canal_cobranca.last()
k = a.set_index('user_id').canal_cobranca.to_frame('retrato').join(ult.rename('evento'), how='inner')
chave('assinaturas.csv × eventos', 'canal do retrato diferente do canal do último início/renovação',
      int((k.retrato != k.evento).sum()), 0)

# ---------------------------------------------------------------- 2. base e churn
corte = ativos('2026-10-01')  # ativo em 30/09 inclusive
print(f'pagantes ativos em 30/09: {len(corte):,}')
conf('Base', 'Pagantes ativos em 30/09/2026', 14753, 'Enunciado, seção 01', len(corte))
conf('Base', 'Status "ativa" no retrato de 01/10, excluindo cortesias', 14753, 'Enunciado, seção 01',
     int((pag.status_atual == 'ativa').sum()))
conf('Base', 'Cortesias (plano e canal fora do dicionário)', 60, 'decisoes.md 29/10/2026',
     int((a.plano_atual == 'cortesia').sum()))
for plano, ref in [('anual', 57), ('mensal', 43)]:
    conf('Base', f'% plano {plano} entre pagantes de 30/09', ref, 'Enunciado, seção 01',
         round(100 * (corte.plano_atual == plano).mean()), 0)
for canal, ref in [('app_store', 36.6), ('google_play', 33.6), ('web_cartao', 20.3), ('web_pix', 9.5)]:
    conf('Base', f'% canal {canal} entre pagantes de 30/09', ref, 'Enunciado, seção 01',
         round(100 * (corte.canal_cobranca == canal).mean(), 1))
conf('Base', 'Pagantes ativos em 01/01/2025', 8540, 'Enunciado, seção 01', len(ativos('2025-01-01')))
conf('Base', 'Pagantes ativos em 01/09/2026 (coorte do K-Means)', 14319, 'Enunciado e decisoes.md 07/11',
     len(ativos('2026-09-01')))

serie = []
for m in pd.date_range('2025-01-01', '2026-09-01', freq='MS'):
    base = ativos(m)
    perdas = int((base.fim < m + pd.offsets.MonthBegin()).sum())
    exp_mes = int(((exp.dia >= m) & (exp.dia < m + pd.offsets.MonthBegin())).sum())
    serie.append({'mes': m.strftime('%Y-%m'), 'ativos_inicio': len(base), 'perdas': perdas,
                  'churn_pct': round(100 * perdas / len(base), 2), 'eventos_assinatura_expirada': exp_mes})
serie = pd.DataFrame(serie)
s25, s26 = serie[serie.mes < '2026'], serie[serie.mes >= '2026']
conf('Churn', 'Churn mensal médio 2025 (%)', 5.6, 'Enunciado, seção 01', round(s25.churn_pct.mean(), 1))
conf('Churn', 'Churn mensal médio jan-set 2026 (%)', 6.6, 'Enunciado, seção 01', round(s26.churn_pct.mean(), 1))
abr = serie.set_index('mes').loc['2026-04']
conf('Churn', 'Abril/2026: perdas', 1154, 'Enunciado, seção 01', int(abr.perdas))
conf('Churn', 'Abril/2026: ativos no início do mês', 14237, 'Enunciado, seção 01', int(abr.ativos_inicio))
conf('Churn', 'Abril/2026: churn (%)', 8.1, 'Enunciado, seção 01', round(abr.churn_pct, 1))
for mes, ref in [('2026-08', 5.9), ('2026-09', 5.0)]:
    conf('Churn', f'Churn {mes} (%)', ref, 'Enunciado, seção 01', round(serie.set_index('mes').loc[mes, 'churn_pct'], 1))
conf('Churn', 'Saídas da coorte de 01/09 em setembro', 714, 'decisoes.md 07/11', int(serie.iloc[-1].perdas))

fins_js = pag[(pag.fim >= '2026-06-01') & (pag.fim < '2026-10-01')]
conf('Saídas jun-set', 'Assinaturas terminadas de junho a setembro/2026', 3389, 'Enunciado, seção 02', len(fins_js))
conf('Saídas jun-set', '… pela loja', 2271, 'Enunciado, seção 02', int(fins_js.canal_cobranca.isin(LOJA).sum()))
conf('Saídas jun-set', '… pelo site', 1118, 'Enunciado, seção 02', int((~fins_js.canal_cobranca.isin(LOJA)).sum()))
conf('Saídas jun-set', 'Delas, contas que responderam à pesquisa', 353, 'Enunciado, seção 02',
     int(q.user_id.drop_duplicates().isin(fins_js.user_id).sum()))
conf('Pesquisa', 'Respostas', 643, 'Dicionário, seção 11', len(q))
conf('Pesquisa', 'Contas que responderam', 641, 'Dicionário, seção 11', q.user_id.nunique())
conf('Pesquisa', 'Respostas de quem seguia ativo em 30/09', 289, 'Dicionário, seção 11',
     int(q.user_id.isin(corte.user_id).sum()))

# Campanha às 10h de 10/08: conta quem começou até 10/08 e quem terminou em 10/08 ou depois.
# Dá 14.122. As 2 a mais são as únicas que terminaram em 10/08 por falha de pagamento (após período de
# carência); as 33 sorteadas que terminaram no dia tinham desligado a renovação. Excluir todos em
# carência não serve (tiraria 16, 15 deles sorteados), então fica como ressalva.
d = pd.Timestamp('2026-08-10')
camp_base = pag[(pag.ini <= d) & (pag.fim.isna() | (pag.fim >= d))]
fora = camp_base[~camp_base.user_id.isin(c.user_id)]
print(f'base da campanha pelo retrato: {len(camp_base):,}; fora do sorteio: {len(fora)} '
      f'(motivo_fim: {fora.motivo_fim.value_counts().to_dict()})')
conf('Campanha', 'Pagantes em 10/08/2026 pelo retrato (início até 10/08, fim em 10/08 ou depois)', 14120,
     'Enunciado, seção 02', len(camp_base), 2)
conf('Campanha', 'Linhas da campanha que eram pagantes em 10/08', 14120, 'Dicionário, seção 05',
     int(c.user_id.isin(camp_base.user_id).sum()))

# ---------------------------------------------------------------- 3. receita de setembro
p['cent'] = (p.valor.str.replace('R$', '', regex=False).str.replace(' ', '', regex=False)
             .str.replace(',', '.', regex=False).astype(float) * 100).round().astype(int)
p['dt'] = brasilia(p.data_hora)
p['duplicado_tecnico'] = marcar_pagamentos_duplicados(p, data_col='dt', valor_col='cent')
p['conta_teste'] = p.user_id.isin(contas_teste(u))
conf('Receita histórica', 'Repetições técnicas em todo o arquivo', 1941, 'Correção do professor, item 3.1', int(p.duplicado_tecnico.sum()))
set_ = p[(p.dt >= '2026-09-01') & (p.dt < '2026-10-01')]
ap = set_[set_.status == 'aprovado']
rep = ap.duplicado_tecnico
ok = ap[~rep & ~ap.conta_teste]
print(f'cobranças de setembro: {len(set_):,}; aprovadas: {len(ap):,}; repetições técnicas: {int(rep.sum())}; '
      f'aprovadas sem repetição: {len(ok):,}')
reais = lambda cent: float(Decimal(int(cent)) / 100)
conf('Receita set/2026', 'Cobranças aprovadas (lançamentos)', 7176, 'Etapa 1', len(ap))
conf('Receita set/2026', 'Aprovações registradas (R$)', 499402.40, 'Etapa 1', reais(ap.cent.sum()), 0.005)
conf('Receita set/2026', 'Repetições técnicas (mesma conta, instante, método e valor)', 93, 'Etapa 1', int(rep.sum()))
conf('Receita set/2026', 'Valor das repetições (R$)', 6830.70, 'Etapa 1', reais(ap[rep].cent.sum()), 0.005)
conf('Receita set/2026', 'Receita bruta sem repetições (R$)', 492571.70, 'Etapa 1 / aula 2', reais(ok.cent.sum()), 0.005)
liq = sum(Decimal(int(v)) * (1 - TAXA[m]) for v, m in zip(ok.cent, ok.metodo)) / 100
liq2 = liq.quantize(Decimal('0.01'), ROUND_HALF_UP)
print(f'receita líquida de setembro: R$ {liq2}')
conf('Receita set/2026', 'Receita líquida após taxas de loja, cartão e Pix (R$)', 436442.00, 'Aula 2 (referência)',
     float(liq2), 0.5)
for cent, metodo, ref in [(3990, 'app_store', 33.92), (3990, 'cartao', 38.50), (3990, 'pix_automatico', 39.50),
                          (29990, 'app_store', 254.92)]:
    v = (Decimal(cent) * (1 - TAXA[metodo]) / 100).quantize(Decimal('0.01'), ROUND_HALF_UP)
    conf('Receita set/2026', f'Líquido unitário {cent / 100:.2f} via {metodo} (R$)', ref, 'Enunciado, seção 03',
         float(v), 0.005)
devol = set_[set_.status.isin(['chargeback', 'estornado'])]

receita = (ok.assign(canal=ok.metodo.where(~ok.metodo.isin(LOJA), 'loja'),
                     liquido=[float(Decimal(int(v)) * (1 - TAXA[m]) / 100) for v, m in zip(ok.cent, ok.metodo)])
           .groupby('metodo').agg(cobrancas=('cent', 'size'), bruto_reais=('cent', lambda s: s.sum() / 100),
                                  liquido_reais=('liquido', 'sum')).round(2))
receita.loc['total'] = receita.sum().round(2)
receita['taxa_pct'] = [float(TAXA[m] * 100) if m in TAXA else None for m in receita.index]

# Receita histórica por mês, com a mesma regra de deduplicação e taxas por método.
hist = p[(p.status == 'aprovado') & ~p.duplicado_tecnico & ~p.conta_teste & (p.dt < '2026-10-01')].copy()
hist['mes'] = hist.dt.dt.to_period('M').astype(str)
hist['liquido_decimal'] = [Decimal(int(v)) * (1 - TAXA[m]) / 100 for v, m in zip(hist.cent, hist.metodo)]
receita_mensal = hist.groupby('mes').agg(cobrancas=('cent','size'), bruto_reais=('cent', lambda s: Decimal(int(s.sum())) / 100), liquido_reais=('liquido_decimal', lambda s: sum(s).quantize(Decimal('0.01'), ROUND_HALF_UP)))
# ---------------------------------------------------------------- saídas
OUT.mkdir(parents=True, exist_ok=True)
v = pd.DataFrame(linhas, columns=['bloco', 'indicador', 'referencia', 'fonte_referencia', 'recalculado', 'tolerancia'])
def situacao(ref, rec, tol):
    dif = abs(float(ref) - float(rec))
    if dif < 1e-9 or (dif <= tol and tol <= 0.5):  # igual ou só arredondamento da referência
        return 'ok'
    return 'ressalva' if dif <= tol else 'divergente'


v['status'] = [situacao(r, x, t) for r, x, t in zip(v.referencia, v.recalculado, v.tolerancia)]
v.drop(columns='tolerancia').to_csv(OUT / 'valores_recalculados.csv', index=False)
ch = pd.DataFrame(chaves, columns=['arquivo', 'teste', 'valor', 'esperado', 'status'])
ch.to_csv(OUT / 'validacao_chaves.csv', index=False)
serie.to_csv(OUT / 'serie_churn_mensal.csv', index=False)
receita.to_csv(OUT / 'receita_setembro_por_metodo.csv')
receita_mensal.to_csv(OUT / 'receita_mensal_sem_duplicidades.csv')

print(f'\nchaves: {(ch.status == "ok").sum()}/{len(ch)} ok')
print(ch[ch.status != 'ok'].to_string(index=False) if (ch.status != 'ok').any() else '')
print(f'valores: {(v.status == "ok").sum()}/{len(v)} ok')
print(v[v.status != 'ok'].to_string(index=False) if (v.status != 'ok').any() else '')
print(f'devoluções de setembro (chargeback e estorno, fora do líquido): {len(devol)} cobranças, '
      f'R$ {reais(devol.cent.sum()):,.2f}')
print(receita.to_string())
