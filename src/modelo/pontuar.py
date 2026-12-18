"""T3 e T4 · Score dos pagantes de 30/09/2026 e regra de contato.

O score estima a saída até 29/11/2026. A regra, em regra_contato.json, decide quem contatar, por qual
canal e com qual oferta; ela usa o score, mas é separada do modelo para poder mudar sem retreinar.

Executar da raiz, depois de treinar.py: python src/modelo/pontuar.py
Lista por assinante em dados/processados/modelo/ (fora do Git); só agregados em saidas/modelo/.
"""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from base import ATRIBUTOS, GRUPOS, OUT, PROC, ROOT

REGRA = json.loads((Path(__file__).parent / 'regra_contato.json').read_text(encoding='utf-8'))
TOTAL = 14753
ORDEM_FAIXA = ['alto', 'médio', 'baixo']


def faixa(score, regra=REGRA):
    f = regra['faixas_de_risco']
    return np.select([score >= f['alto'], score >= f['medio']], ORDEM_FAIXA[:2], ORDEM_FAIXA[2])


def situacao(x):
    """Situação do contrato: define se a pessoa pode sair na janela e se já decidiu."""
    desl, anual, janela = x.renovacao_desligada.eq(1), x.plano.eq('anual'), x.anual_renova_60d.eq(1)
    return np.select([desl & anual & ~janela, desl, ~anual, janela],
                     ['renovação desligada, vence depois de 60 dias', 'renovação desligada, vence em 60 dias',
                      'mensal, renovação ligada', 'anual, renova em 60 dias'], 'anual, renova depois de 60 dias')


def sorteio(ids, semente):
    """Número entre 0 e 1 fixo por pessoa: o mesmo assinante cai sempre no mesmo grupo."""
    return np.array([int(hashlib.sha256(f'{semente}:{i}'.encode()).hexdigest()[:12], 16) / 16 ** 12 for i in ids])


def decidir(x, regra=REGRA, corte_whatsapp=None):
    """Aplica a regra de contato. Recebe score, situação e dias até a renovação; devolve decisão, canal, oferta e grupo.

    Na base inteira, o WhatsApp vai para os maiores scores até o limite do mês. No app, que vê uma pessoa por vez,
    corte_whatsapp é o score do último contatado por WhatsApp, e o sorteio já vem pronto na coluna sorteio."""
    r = x.sort_values(['score', 'user_id'], ascending=[False, True]).copy()
    r['decisao'], r['canal_contato'], r['oferta'], r['grupo_teste'] = 'não contatar', '', '', ''
    u = r.sorteio.to_numpy() if 'sorteio' in r else sorteio(r.user_id, regra['semente'])

    m = r.situacao.eq('mensal, renovação ligada').to_numpy()
    controle = m & (u < regra['controle_mensal'])
    tratado = m & ~controle
    zap = tratado & (np.cumsum(tratado) <= regra['whatsapp_por_mes'] if corte_whatsapp is None else r.score.ge(corte_whatsapp).to_numpy())
    r.loc[tratado, ['decisao', 'canal_contato', 'oferta', 'grupo_teste']] = ['contatar', 'push e e-mail', regra['oferta_mensal'], 'tratado']
    if 'persona' in r:  # decisão D4: um desafio por perfil; quem não tem persona fica com a oferta padrão
        por_persona = r.persona.map(regra.get('oferta_mensal_por_persona', {}))
        r.loc[tratado, 'oferta'] = por_persona[tratado].fillna(regra['oferta_mensal']).to_numpy()
    r.loc[zap, 'canal_contato'] = 'WhatsApp'
    r.loc[controle, ['decisao', 'grupo_teste']] = ['controle (sem contato)', 'controle']

    a = (r.situacao.eq('anual, renova em 60 dias') & r.score.ge(regra['anual_score_min'])
         & r.dias_ate_renovacao.between(regra['anual_dias_min'], regra['anual_dias_max'])).to_numpy()
    controle = a & (u < regra['controle_anual'])
    tratado = a & ~controle
    tratado &= np.cumsum(tratado) <= regra['cs_por_mes']
    r.loc[tratado, ['decisao', 'canal_contato', 'oferta', 'grupo_teste']] = ['contatar (piloto)', 'CS', regra['oferta_anual'], 'tratado']
    r.loc[controle, ['decisao', 'grupo_teste']] = ['controle (sem contato)', 'controle']

    s = r.situacao
    r['porque'] = np.select(
        [r.decisao.eq('contatar'), r.decisao.eq('contatar (piloto)'), r.decisao.eq('controle (sem contato)'),
         s.str.startswith('renovação desligada'), s.eq('anual, renova depois de 60 dias')],
        ['Plano mensal: foi onde a mensagem reduziu a saída em agosto.',
         'Plano anual perto da renovação e com risco: piloto com controle, porque o efeito do CS ainda não foi medido.',
         'Sorteado para o grupo de controle, que mede o efeito da ação.',
         'Já desligou a renovação: em agosto, a mensagem não mudou a saída deste grupo.',
         'Longe da renovação: a mensagem pode lembrar a pessoa de cancelar.'],
        'Perto da renovação, mas fora do público do piloto: em agosto, cupom e conteúdo aumentaram o desligamento no anual.')
    return r.sort_index()


def motivos(modelo, x, n=3):
    """O que mais empurra o risco de cada pessoa para cima, na comparação com a média do treino.
    Vale para a regressão logística: peso × distância da média, somado por grupo de atributos."""
    z = (x[ATRIBUTOS].to_numpy(float) - modelo[0].mean_) / modelo[0].scale_ * modelo[-1].coef_[0]
    z = pd.DataFrame(z, columns=ATRIBUTOS, index=x.index)
    c = pd.DataFrame({g: z[cols].sum(axis=1) for g, cols in GRUPOS.items()})
    num = lambda v: int(round(v))

    def texto(g, l):
        if g == 'Plano e momento da renovação':
            return 'Plano mensal: pode sair a cada mês' if l.plano == 'mensal' else f"Plano anual {'vence' if l.renovacao_desligada else 'renova'} em {num(l.dias_ate_renovacao)} dias"
        if g == 'Frequência de treino':
            if l.sem_treino_60d:
                return 'Nenhum treino nos últimos 60 dias'
            return f'{num(l.dias_sem_treinar)} dias sem treinar' if l.dias_sem_treinar >= 7 else f'{num(l.treinos_30d)} treinos nos últimos 30 dias, contra {num(l.treinos_31_60d)} nos 30 anteriores'
        if g == 'Tempo de assinatura':
            return f'Assina há {num(l.tempo_casa_dias)} dias' if l.tempo_casa_dias >= 1 else 'Assinou no dia da análise'
        if g == 'Cobrança':
            return 'Cobrança recusada nos últimos 90 dias' if l.recusas_90d or l.carencia_90d else None
        return {'Renovação desligada': 'Já desligou a renovação automática' if l.renovacao_desligada else None,
                'Suporte': 'Abriu chamado no suporte nos últimos 90 dias' if l.tickets_90d else None,
                'Uso do app': f'{num(l.sessoes_app_mes)} aberturas do app no mês'}.get(g)  # perfil, tipo de treino e canal de pagamento não viram motivo

    saida = []
    for l, pesos in zip(x.itertuples(), c.to_numpy()):
        ts = [texto(c.columns[i], l) for i in np.argsort(-pesos) if pesos[i] > 0.20]
        saida.append(' · '.join([t for t in ts if t][:n]) or 'Nenhum sinal de risco acima da média')
    return pd.Series(saida, index=x.index)


def executar():
    pac = joblib.load(PROC / 'modelo.joblib')
    x = pd.read_parquet(PROC / 'base_aplicacao.parquet')
    x['score'] = pac['modelo'].predict_proba(x[pac['atributos']])[:, 1]
    # Persona de 30/09: o K-Means de 01/09 aplicado a agosto e setembro (src/segmentacao/classificar_3009.py)
    g = pd.read_csv(ROOT / 'dados/processados/segmentacao/grupos_3009.csv', usecols=['user_id', 'grupo']).set_index('user_id').grupo
    x['persona'] = x.user_id.map(g)
    if x.persona.isna().any():
        raise ValueError('Assinante de 30/09 sem persona; rodar classificar_3009.py antes')
    x['faixa'], x['situacao'] = faixa(x.score), situacao(x)
    x = decidir(x)
    x['motivos'] = motivos(pac['modelo'], x)
    if len(x) != TOTAL or x.user_id.duplicated().any():
        raise ValueError(f'Esperados {TOTAL} assinantes, encontrados {len(x)}')
    x.to_parquet(PROC / 'score_3009.parquet', index=False)

    # taxa observada no teste para a mesma situação e faixa: é o que Negócios deve usar no ROI
    t = pd.read_parquet(PROC / 'base_teste.parquet').drop(columns='saiu_60d').merge(pd.read_parquet(PROC / 'score_teste.parquet'), on='user_id', validate='one_to_one')
    t['faixa'], t['situacao'] = faixa(t.score), situacao(t)
    tx = t.groupby(['situacao', 'faixa']).agg(assinantes_teste=('score', 'size'), score_medio_teste=('score', 'mean'), saida_real_teste=('saiu_60d', 'mean')).reset_index()
    hoje = x.groupby(['situacao', 'faixa']).agg(assinantes_3009=('score', 'size'), score_medio_3009=('score', 'mean')).reset_index()
    tx = hoje.merge(tx, on=['situacao', 'faixa'], how='left')
    tx['saidas_esperadas_60d'] = tx.assinantes_3009 * tx.saida_real_teste

    x = x.merge(tx[['situacao', 'faixa', 'saida_real_teste']], on=['situacao', 'faixa'], how='left')
    seg = x.groupby(['persona', 'plano', 'situacao', 'decisao', 'canal_contato', 'oferta', 'grupo_teste', 'faixa']).agg(
        assinantes=('score', 'size'), score_medio=('score', 'mean'), saidas_esperadas_60d=('saida_real_teste', 'sum')).reset_index()
    plano = x.groupby(['decisao', 'canal_contato', 'oferta']).agg(assinantes=('score', 'size'), score_medio=('score', 'mean'),
                                                          saidas_esperadas_60d=('saida_real_teste', 'sum')).reset_index()
    plano['custo_contato_rs'] = plano.assinantes * plano.canal_contato.map(REGRA['custo']).fillna(0)
    per = x.assign(alto=x.faixa.eq('alto'), ligada_alto=x.faixa.eq('alto') & x.renovacao_desligada.eq(0),
                   contato=x.decisao.str.startswith('contatar')).groupby('persona').agg(
        assinantes=('score', 'size'), score_medio=('score', 'mean'), risco_alto=('alto', 'sum'),
        risco_alto_renovacao_ligada=('ligada_alto', 'sum'), contatar=('contato', 'sum')).reset_index()
    for nome, tab in [('score_por_situacao', tx), ('score_por_persona', per), ('plano_contato', plano), ('segmentos_para_negocios', seg)]:
        tab.round(4).to_csv(OUT / f'{nome}.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30); pd.set_option('display.max_colwidth', 110)
    for tab in (tx, per, plano):
        print('\n' + tab.round(3).to_string(index=False))
    print('\nexemplos de motivos (sem ID):')
    for s in x.situacao.unique():
        print(' -', s, '|', x[x.situacao.eq(s)].sample(1, random_state=1).motivos.item())


if __name__ == '__main__':
    executar()
