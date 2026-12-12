"""Uplift da campanha de 10/08/2026 por intenção de tratar (ITT).

Compara cada grupo sorteado (desafio, cupom, conteúdo) com o controle, que foi sorteado
para não receber nada. Conta pelo grupo do sorteio, abrindo ou não a mensagem.

Desfechos, todos até 30/09/2026 (data de corte):
- saída efetiva: evento `assinatura_expirada` entre 10/08 e 30/09 (dia de Brasília);
- intenção de sair: evento `renovacao_automatica_desligada` depois do envio (10/08 10h) e até 30/09.

Plano e canal são os do último início ou renovação antes do envio (eventos), não os do retrato.
Só grava tabelas agregadas em saidas/campanha/.

Rodar da raiz do projeto:  python src/campanha/uplift_campanha.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / 'dados' / 'brutos'
OUT = RAIZ / 'saidas' / 'campanha'
OUT.mkdir(parents=True, exist_ok=True)

ENVIO = pd.Timestamp('2026-08-10 10:00')        # enviado_em de todas as mensagens
DIA_ENVIO = pd.Timestamp('2026-08-10')
FIM = pd.Timestamp('2026-09-30')                 # último dia contado (corte)
LOJA = {'app_store', 'google_play'}
TRATADOS = ['desafio', 'cupom', 'conteudo']
CUSTO_OFERTA = {'mensal': 35.91, 'anual': 25.00}  # enunciado, seção 03
CUSTO_EMAIL = 0.01                               # push sem custo; enunciado, seção 03
VALOR_RETIDO = 89.16                             # Aula 9: R$ 29,72 de margem × 3 meses (premissa)

contagens = []


def passo(etapa, n, obs=''):
    contagens.append({'etapa': etapa, 'linhas': n, 'obs': obs})
    print(f'{etapa}: {n:,} {obs}')


def brasilia(txt):
    """Horário das lojas (com Z) para Brasília; horário do site mantido (mesma regra da validação)."""
    dt = pd.to_datetime(txt.str.replace('Z', '', regex=False).str.replace('T', ' ', regex=False))
    return dt - pd.to_timedelta(txt.str.endswith('Z').astype(int) * 3, unit='h')


# ---------------------------------------------------------------- 1. sorteio
c = pd.read_csv(RAW / 'campanha_ago26.csv', dtype=str, keep_default_na=False)
passo('campanha_ago26.csv', len(c))
assert c.user_id.is_unique, 'user_id repetido na campanha'
for g, n in c.grupo.value_counts().items():
    passo(f'  grupo {g}', n)

# ---------------------------------------------------------------- 2. eventos dos sorteados
e = pd.read_csv(RAW / 'eventos_assinatura.csv', dtype=str, keep_default_na=False)
passo('eventos_assinatura.csv', len(e))
e = e[e.user_id.isin(c.user_id)].copy()
passo('eventos dos sorteados', len(e), f'({e.user_id.nunique():,} contas)')
e['dt'] = brasilia(e.data_hora)

a = pd.read_csv(RAW / 'assinaturas.csv', dtype=str, keep_default_na=False)
a = a[a.user_id.isin(c.user_id)]
passo('assinaturas dos sorteados', len(a), '(uma por conta)')
assert a.user_id.is_unique

# ---------------------------------------------------------------- 3. situação no envio
pag = e[e.evento.isin(['assinatura_iniciada', 'renovacao']) & (e.dt < ENVIO)].sort_values('dt')
ult = pag.groupby('user_id')[['plano', 'canal_cobranca']].last()
base = c[['user_id', 'grupo']].merge(ult, on='user_id', how='left')
passo('sorteados × último início/renovação antes do envio', len(base),
      f'(sem evento antes do envio: {base.plano.isna().sum()})')
ret = a.set_index('user_id')
sem = base.plano.isna()
base.loc[sem, 'plano'] = base.loc[sem, 'user_id'].map(ret.plano_atual)
base.loc[sem, 'canal_cobranca'] = base.loc[sem, 'user_id'].map(ret.canal_cobranca)
base['canal'] = np.where(base.canal_cobranca.isin(LOJA), 'loja', 'site')
base['tempo_dias'] = (DIA_ENVIO - pd.to_datetime(base.user_id.map(ret.inicio))).dt.days
base['tempo_casa'] = pd.cut(base.tempo_dias, [-1, 89, 364, 10**6],
                            labels=['menos de 90 dias', '90 a 364 dias', '1 ano ou mais'])

# renovação automática já desligada no envio: último evento de desligar/religar/renovar antes do envio
flag = e[e.evento.isin(['renovacao_automatica_desligada', 'renovacao_automatica_religada',
                        'assinatura_iniciada', 'renovacao']) & (e.dt < ENVIO)].sort_values('dt')
ultflag = flag.groupby('user_id').evento.last()
base['desligada_no_envio'] = base.user_id.map(ultflag).eq('renovacao_automatica_desligada')

# ---------------------------------------------------------------- 4. desfechos
exp = e[e.evento == 'assinatura_expirada'].copy()
exp['dia'] = exp.dt.dt.normalize()
exp = exp[(exp.dia >= DIA_ENVIO) & (exp.dia <= FIM)]
base['saiu'] = base.user_id.isin(exp.user_id)
base['saiu_dia_envio'] = base.user_id.isin(exp.loc[exp.dia == DIA_ENVIO, 'user_id'])
des = e[(e.evento == 'renovacao_automatica_desligada') & (e.dt >= ENVIO) & (e.dt < FIM + pd.Timedelta(days=1))]
base['desligou'] = base.user_id.isin(des.user_id)
passo('saídas efetivas de 10/08 a 30/09', int(base.saiu.sum()), f'({int(base.saiu_dia_envio.sum())} no próprio 10/08)')
passo('desligaram a renovação depois do envio e até 30/09', int(base.desligou.sum()))

# conferência com o retrato: data_fim no mesmo intervalo
fim = pd.to_datetime(base.user_id.map(ret.data_fim).replace('', None))
pelo_retrato = (fim >= DIA_ENVIO) & (fim <= FIM)
passo('saídas pelo retrato (data_fim no intervalo)', int(pelo_retrato.sum()),
      f'(diferenças com os eventos: {int((pelo_retrato != base.saiu).sum())})')

# ---------------------------------------------------------------- 5. o sorteio equilibrou os grupos?
bal = base.groupby('grupo').agg(
    n=('user_id', 'size'),
    pct_mensal=('plano', lambda s: 100 * (s == 'mensal').mean()),
    pct_loja=('canal', lambda s: 100 * (s == 'loja').mean()),
    tempo_mediano_dias=('tempo_dias', 'median'),
    pct_menos_90_dias=('tempo_dias', lambda s: 100 * (s < 90).mean()),
    pct_renovacao_desligada_no_envio=('desligada_no_envio', lambda s: 100 * s.mean()),
).round(1).reindex(['controle'] + TRATADOS)
bal.to_csv(OUT / 'balanceamento.csv')
print('\nEquilíbrio do sorteio\n', bal.to_string())


# ---------------------------------------------------------------- 6. efeito de cada grupo contra o controle
def efeito(df, desfecho):
    ctl = df[df.grupo == 'controle'][desfecho]
    linhas = []
    for g in TRATADOS:
        trt = df[df.grupo == g][desfecho]
        nt, nc = len(trt), len(ctl)
        pt, pc = trt.mean(), ctl.mean()
        d = pt - pc
        ep = np.sqrt(pt * (1 - pt) / nt + pc * (1 - pc) / nc)
        pp = (trt.sum() + ctl.sum()) / (nt + nc)
        ep0 = np.sqrt(pp * (1 - pp) * (1 / nt + 1 / nc))
        z = d / ep0 if ep0 > 0 else 0.0
        linhas.append({'grupo': g, 'n_grupo': nt, 'n_controle': nc,
                       'eventos_grupo': int(trt.sum()), 'eventos_controle': int(ctl.sum()),
                       'taxa_grupo_pct': 100 * pt, 'taxa_controle_pct': 100 * pc,
                       'diferenca_pp': 100 * d, 'ic95_inf_pp': 100 * (d - 1.96 * ep),
                       'ic95_sup_pp': 100 * (d + 1.96 * ep), 'p_valor': 2 * norm.sf(abs(z))})
    return pd.DataFrame(linhas)


def holm(p):
    ordem = np.argsort(p)
    aj, acc = np.empty(len(p)), 0.0
    for i, k in enumerate(ordem):
        acc = max(acc, min(1.0, (len(p) - i) * p[k]))
        aj[k] = acc
    return aj


cortes = [('geral', None)] + [('plano', 'plano'), ('canal', 'canal'), ('plano_canal', ['plano', 'canal']),
                              ('tempo_casa', 'tempo_casa'), ('renovacao_no_envio', 'desligada_no_envio')]
res = []
for desfecho in ['saiu', 'desligou']:
    for nome, col in cortes:
        partes = [('todos', base)] if col is None else [
            (' · '.join(map(str, k)) if isinstance(k, tuple) else str(k), d)
            for k, d in base.groupby(col, observed=True)]
        for rotulo, d in partes:
            r = efeito(d, desfecho)
            r.insert(0, 'segmento', rotulo)
            r.insert(0, 'corte', nome)
            r.insert(0, 'desfecho', desfecho)
            r['p_holm_3_grupos'] = holm(r.p_valor.to_numpy())
            res.append(r)
    sens = efeito(base[~base.saiu_dia_envio], desfecho)
    sens.insert(0, 'segmento', 'sem quem expirou em 10/08')
    sens.insert(0, 'corte', 'sensibilidade')
    sens.insert(0, 'desfecho', desfecho)
    sens['p_holm_3_grupos'] = holm(sens.p_valor.to_numpy())
    res.append(sens)
res = pd.concat(res, ignore_index=True)
res['leitura'] = np.where(res.corte.isin(['geral', 'sensibilidade']), 'confirmatória', 'exploratória')
num = res.select_dtypes('float').columns
res[num] = res[num].round(4)
res.to_csv(OUT / 'uplift_itt.csv', index=False)

ver = ['desfecho', 'corte', 'segmento', 'grupo', 'n_grupo', 'taxa_grupo_pct', 'taxa_controle_pct',
       'diferenca_pp', 'ic95_inf_pp', 'ic95_sup_pp', 'p_holm_3_grupos']
print('\nEfeito contra o controle (pp; negativo = menos saída)\n',
      res[res.corte.isin(['geral', 'plano', 'canal', 'sensibilidade'])][ver].round(2).to_string(index=False))

# ---------------------------------------------------------------- 7. tradução para o ROI (premissas)
eco = res[(res.desfecho == 'saiu') & (res.corte == 'plano')].copy()
eco['plano'] = eco.segmento
eco['saidas_evitadas_por_1000'] = -eco.diferenca_pp * 10
eco['custo_por_contato_teto'] = CUSTO_EMAIL + np.where(eco.grupo == 'cupom', eco.plano.map(CUSTO_OFERTA), 0.0)
eco['custo_por_saida_evitada'] = np.where(eco.saidas_evitadas_por_1000 > 0,
                                          eco.custo_por_contato_teto * 1000 / eco.saidas_evitadas_por_1000, np.nan)
eco['uplift_minimo_pp'] = 100 * eco.custo_por_contato_teto / VALOR_RETIDO
eco = eco[['plano', 'grupo', 'diferenca_pp', 'ic95_inf_pp', 'ic95_sup_pp', 'saidas_evitadas_por_1000',
           'custo_por_contato_teto', 'custo_por_saida_evitada', 'uplift_minimo_pp']].round(2)
eco.to_csv(OUT / 'custo_por_saida_evitada.csv', index=False)
print('\nTradução para o ROI (cupom no teto: todos do grupo usam a oferta)\n', eco.to_string(index=False))

# ---------------------------------------------------------------- 8. o cupom aparece nas cobranças?
p = pd.read_csv(RAW / 'pagamentos.csv', dtype=str, keep_default_na=False)
p = p[p.user_id.isin(c.loc[c.grupo == 'cupom', 'user_id']) & (p.status == 'aprovado')]
p = p[(brasilia(p.data_hora) >= ENVIO) & (brasilia(p.data_hora) < FIM + pd.Timedelta(days=1))]
desc = p.valor.astype(float).isin([round(39.90 * 0.7, 2)]).sum()
passo('cobranças aprovadas do grupo cupom de 10/08 a 30/09', len(p),
      f'(com 30% de desconto: {int(desc)}; valores: {sorted(p.valor.unique().tolist())})')

pd.DataFrame(contagens).to_csv(OUT / 'contagens.csv', index=False)
print(f'\nArquivos em {OUT.relative_to(RAIZ)}/')
