"""Planilha de ROI do plano de retenção (Board Deck, slides 3 a 5).

Gera saidas/roi/Vitaliza_ROI.xlsx com fórmulas abertas: quem muda uma premissa vê todos os números mudarem.
O público vem do plano de contato do modelo (saidas/modelo/plano_contato.csv); as demais premissas estão
na aba Premissas, cada uma com a fonte. Rodar: python src/roi/planilha.py
"""
from pathlib import Path

import pandas as pd
import xlsxwriter

ROOT = Path(__file__).resolve().parents[2]
PLANO = ROOT / 'saidas/modelo/plano_contato.csv'
SAIDA = ROOT / 'saidas/roi/Vitaliza_ROI.xlsx'

FONTE = 'Arial'
AZUL, VERDE, AMARELO, CINZA = '#0000FF', '#008000', '#FFFF00', '#595959'
REAIS = '"R$" #,##0.00;("R$" #,##0.00);"-"'
REAIS0 = '"R$" #,##0;("R$" #,##0);"-"'
PCT = '0.0%;(0.0%);"-"'
INT = '#,##0;(#,##0);"-"'
DEC1 = '#,##0.0;(#,##0.0);"-"'
VEZES = '0.0"x";(0.0"x");"-"'

# (nome, rótulo, valor ou fórmula, formato, unidade, fonte)
PREMISSAS = [
    ('Preço e margem', None),
    ('preco_mensal', 'Preço do plano mensal', 39.90, REAIS, 'R$ por mês', 'Enunciado, seção 03; pagamentos.csv desde 01/03/2026'),
    ('preco_anual', 'Preço do plano anual', 299.90, REAIS, 'R$ por ano', 'Enunciado, seção 03'),
    ('taxa_loja', 'Taxa da loja (App Store e Google Play)', 0.15, PCT, 'da receita', 'Enunciado, seção 03. É a maior taxa (cartão 3,5%, Pix 0,99%): a conta fica conservadora'),
    ('custo_servir', 'Custo de servir', 4.20, REAIS, 'R$ por assinante por mês', 'Enunciado, seção 03'),
    ('margem_mensal', 'Margem mensal do plano mensal', '=preco_mensal*(1-taxa_loja)-custo_servir', REAIS, 'R$ por mês', 'Cálculo. Confere com a Aula 9: R$ 29,72'),
    ('liquido_anual', 'Receita líquida do plano anual', '=preco_anual*(1-taxa_loja)', REAIS, 'R$ por ano', 'Cálculo. Confere com a validação: R$ 254,92'),
    ('margem_anual', 'Margem de um ano do plano anual', '=liquido_anual-12*custo_servir', REAIS, 'R$ por ano', 'Cálculo. Confere com Premissas_Custo_ROI.md: R$ 204,52'),
    ('meses_retidos', 'Meses de margem contados por saída evitada', 3, INT, 'meses', 'Aula 9: valor de um cliente retido = margem × 3 meses'),
    ('valor_retido_mensal', 'Valor de uma saída evitada no mensal', '=margem_mensal*meses_retidos', REAIS, 'R$', 'Cálculo. A Aula 9 chega a R$ 89,16 com a margem arredondada'),
    ('Saída e LTV', None),
    ('saida60_mensal', 'Saída do plano mensal em 60 dias', 0.1469, PCT, 'dos assinantes', 'Modelo, base de teste (31/07 a 29/09): 844 de 5.746. saidas/modelo/base_contagens.csv'),
    ('churn_mensal', 'Saída do plano mensal por mês', '=1-(1-saida60_mensal)^(1/2)', PCT, 'ao mês', 'Cálculo: taxa de 60 dias convertida para 30 dias'),
    ('ltv_mensal', 'LTV do assinante mensal', '=margem_mensal/churn_mensal', REAIS, 'R$', 'Cálculo: margem mensal ÷ saída mensal (vida média de 1 ÷ saída meses)'),
    ('saida60_ligada', 'Saída em 60 dias do mensal com renovação ligada (o público do plano)', 0.1111, PCT, 'dos assinantes',
     'Modelo, base de teste: 612 de 5.511. saidas/modelo/corte_contatavel.csv. Base dos KPIs: o controle é sorteado neste público'),
    ('Métrica do Conselho', None),
    ('churn_2026', 'Churn mensal de 2026', 0.066, PCT, 'ao mês', 'Enunciado do case, seção 01'),
    ('churn_2025', 'Churn mensal de 2025', 0.056, PCT, 'ao mês', 'Enunciado do case, seção 01'),
    ('pagantes', 'Assinantes pagantes em 30/09', 14753, INT, 'assinantes', 'saidas/modelo/score_por_situacao.csv (base de 30/09)'),
    ('Canais de contato', None),
    ('custo_push_email', 'Push e e-mail, por contato', 0.01, REAIS, 'R$', 'Enunciado, seção 03 (push desprezível, e-mail R$ 0,01)'),
    ('custo_whats', 'WhatsApp, por mensagem', 0.40, REAIS, 'R$', 'Enunciado, seção 03'),
    ('custo_cs', 'CS (ligação ou chat ativo), por atendimento', 18.00, REAIS, 'R$', 'Enunciado, seção 03'),
    ('teto_whats', 'Teto de WhatsApp', 1500, INT, 'mensagens por mês', 'Enunciado, seção 03'),
    ('teto_cs', 'Teto de CS', 300, INT, 'atendimentos por mês', 'Enunciado, seção 03'),
    ('IA generativa (Claude Haiku 5.5)', None),
    ('tokens_entrada', 'Tokens de entrada por chamada (duas variantes)', 1500, INT, 'tokens', 'Premissa: instrução, segmento, score e variáveis do cliente'),
    ('tokens_saida', 'Tokens de saída por chamada (duas variantes)', 250, INT, 'tokens', 'Premissa estimada para as duas variantes; não medida em chamada real'),
    ('usd_entrada', 'Preço de entrada', 0.10, '"US$" 0.00', 'por milhão de tokens', 'Tabela de preços da Anthropic, consultada em 12/12/2026'),
    ('usd_saida', 'Preço de saída', 0.50, '"US$" 0.00', 'por milhão de tokens', 'Idem'),
    ('cambio', 'Câmbio', 5.71, '"R$" 0.00', 'R$ por US$', 'Dólar comercial em 09/12/2026'),
    ('custo_ia_msg', 'Custo de IA por chamada (duas variantes)', '=(tokens_entrada*usd_entrada+tokens_saida*usd_saida)/1000000*cambio', '"R$" 0.0000', 'R$', 'Cálculo'),
    ('infra_usd_mes', 'Servidor do app (2 GB de memória, 2 vCPUs)', 12, '"US$" 0.00', 'por mês', 'Premissa do grupo: Amazon Lightsail, Linux 2 GB, tabela da AWS consultada em 17/12/2026'),
    ('meses_ciclo', 'Duração de um ciclo do plano', 2, INT, 'meses', 'Janela de 60 dias do modelo'),
    ('custo_infra', 'Infraestrutura do app por ciclo', '=infra_usd_mes*cambio*meses_ciclo', REAIS, 'R$', 'Cálculo'),
    ('Ofertas', None),
    ('custo_desafio', 'Desafio por perfil (decisão D4)', 0, REAIS, 'R$ por pessoa', 'Enunciado, seção 03: plano ou conteúdo personalizado, sem custo direto'),
    ('desconto_cupom', 'Cupom: desconto', 0.30, PCT, 'do preço', 'Enunciado, seção 03'),
    ('meses_cupom', 'Cupom: duração', 3, INT, 'meses', 'Enunciado, seção 03'),
    ('custo_cupom', 'Cupom: custo por pessoa que usa', '=preco_mensal*desconto_cupom*meses_cupom', REAIS, 'R$', 'Cálculo: R$ 35,91'),
    ('mes_gratis_anual', 'Anual: um mês grátis, custo por pessoa que usa', '=liquido_anual/12', REAIS, 'R$',
     'Oferta 1_mes_gratis do anual (campanha de agosto). Cálculo: receita líquida do anual ÷ 12 = R$ 21,24'),
    ('Orçamento', None),
    ('orcamento', 'Orçamento mensal de CRM', 40000, REAIS0, 'R$ por mês', 'Enunciado, seção 03. Já inclui descontos e IA'),
]

CENARIOS = [  # efeito do desafio na saída do mensal: intervalo de 95% da campanha de agosto
    ('Pessimista', 0.010, 'limite inferior do intervalo de 95%'),
    ('Base', 0.035, 'efeito medido'),
    ('Otimista', 0.059, 'limite superior do intervalo de 95%'),
]


def main():
    bruto = pd.read_csv(PLANO).fillna({'canal_contato': '', 'oferta': ''})
    # com a decisão D4, o mensal tem uma linha por oferta; a planilha soma por decisão e canal
    bruto['peso_score'] = bruto.score_medio * bruto.assinantes
    plano = bruto.groupby(['decisao', 'canal_contato'], sort=False).agg(
        oferta=('oferta', lambda o: ' · '.join(sorted(set(o) - {''}))), assinantes=('assinantes', 'sum'),
        peso_score=('peso_score', 'sum'), saidas_esperadas_60d=('saidas_esperadas_60d', 'sum')).reset_index()
    plano['score_medio'] = plano.peso_score / plano.assinantes
    print('Plano de contato:', len(bruto), 'linhas ->', len(plano), 'grupos;', int(plano.assinantes.sum()), 'assinantes')
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(SAIDA)
    wb.set_properties({'title': 'Vitaliza: ROI do plano de retenção', 'author': 'Grupo 8'})
    base = {'font_name': FONTE, 'font_size': 10, 'valign': 'top'}

    def f(**k):
        return wb.add_format({**base, **k})

    titulo = f(bold=True, font_size=14)
    secao = f(bold=True, font_size=11, bottom=1)
    cab = f(bold=True, bg_color='#E8F5EE', bottom=1, text_wrap=True)
    texto = f(text_wrap=True)
    nota = f(font_color=CINZA, italic=True, text_wrap=True)
    negrito = f(bold=True)

    def entrada(fmt, chave=False):
        return f(num_format=fmt, font_color=AZUL, **({'bg_color': AMARELO} if chave else {}))

    def formula(fmt, cor='#000000', bold=False):
        return f(num_format=fmt, font_color=cor, bold=bold)

    # ---------------- Leia-me
    ws = wb.add_worksheet('Leia-me')
    ws.set_column('A:A', 110)
    linhas = [
        ('Vitaliza: ROI do plano de retenção', titulo),
        ('Grupo 8 · dados até 30/09/2026 · gerada por src/roi/planilha.py', nota),
        ('', None),
        ('O que a planilha responde', secao),
        ('Quanto o plano de contato do modelo (Caminho B: agir antes do cancelamento, pelo score de risco) devolve em margem, '
         'quanto custa e em quanto tempo se paga, em três cenários de efeito.', texto),
        ('', None),
        ('Abas', secao),
        ('Premissas: preços, taxas, margem, LTV, canais, IA, ofertas e orçamento, cada um com a fonte.', texto),
        ('Público: quantas pessoas cada decisão alcança, vindo do plano de contato do modelo para 30/09.', texto),
        ('Cenários: saídas evitadas, valor retido, custos, ROI, payback, efeito mínimo para se pagar e a comparação com o cupom.', texto),
        ('Plano em ondas: como usar o saldo do orçamento. A onda 1 é o plano acima; as ondas 2 e 3 começam como piloto com controle '
         'e só escalam se passarem do efeito mínimo para se pagar.', texto),
        ('', None),
        ('Cores', secao),
        ('Azul: número digitado (premissa ou dado). Fundo amarelo: premissa-chave, que vale a pena testar. '
         'Preto: fórmula. Verde: fórmula que busca outra aba.', texto),
        ('', None),
        ('Limitações', secao),
        ('1. O efeito do desafio foi medido por push e e-mail na campanha de agosto. Para o WhatsApp, a planilha usa o mesmo efeito: é premissa, não resultado.', texto),
        ('2. O efeito é a redução média, em pontos percentuais, no mensal da campanha. O plano contata quem tem mais risco; '
         'se o efeito crescer com o risco, a conta está subestimada.', texto),
        ('3. No anual, a campanha não reduziu a saída. O piloto de CS entra com efeito zero nos três cenários: '
         'é custo de aprender, com grupo de controle, e não ganho esperado.', texto),
        ('4. Quem já desligou a renovação não é contatado (decisão D2): saiu cerca de 29% com ou sem mensagem na campanha.', texto),
        ('5. O valor por saída evitada segue a Aula 9 (margem de 3 meses). A linha com o LTV mostra o teto, se a pessoa ficar a vida média toda.', texto),
        ('6. A conta vale para um ciclo do plano (janela de 60 dias a partir de 30/09/2026).', texto),
        ('7. A campanha mediu um desafio único de 6 semanas. O desafio por perfil (decisão D4) usa o mesmo efeito; '
         'o grupo de controle de cada perfil vai mostrar se ele muda.', texto),
    ]
    for i, (t, fm) in enumerate(linhas):
        ws.write(i, 0, t, fm) if fm else ws.write(i, 0, t)

    # ---------------- Premissas
    ws = wb.add_worksheet('Premissas')
    ws.set_column('A:A', 46)
    ws.set_column('B:B', 14)
    ws.set_column('C:C', 24)
    ws.set_column('D:D', 90)
    ws.write('A1', 'Premissas', titulo)
    ws.write('A2', 'Azul: número digitado. Preto: fórmula. Mudar um valor azul atualiza a aba Cenários.', nota)
    ws.write_row('A4', ['Premissa', 'Valor', 'Unidade', 'Fonte'], cab)
    r = 4
    for p in PREMISSAS:
        if p[1] is None:
            r += 1
            ws.write(r, 0, p[0], secao)
            r += 1
            continue
        nome, rotulo, valor, fmt, unidade, fonte = p
        ws.write(r, 0, rotulo, texto)
        if isinstance(valor, str):
            ws.write_formula(r, 1, valor, formula(fmt))
        else:
            ws.write_number(r, 1, valor, entrada(fmt))
        ws.write(r, 2, unidade, texto)
        ws.write(r, 3, fonte, nota)
        wb.define_name(nome, f"=Premissas!$B${r + 1}")
        r += 1

    # ---------------- Público
    ws = wb.add_worksheet('Público')
    ws.set_column('A:A', 24)
    ws.set_column('B:B', 18)
    ws.set_column('C:C', 60)
    ws.set_column('D:F', 16)
    ws.write('A1', 'Público do plano de contato em 30/09/2026', titulo)
    ws.write('A2', 'Fonte: saidas/modelo/plano_contato.csv (modelo de saída em 60 dias e regra de contato, PR 11).', nota)
    ws.write_row('A4', ['Decisão', 'Canal', 'Oferta', 'Assinantes', 'Score médio', 'Saídas esperadas em 60 dias'], cab)
    pos = {}
    for i, l in enumerate(plano.itertuples(), start=4):
        ws.write(i, 0, l.decisao, texto)
        ws.write(i, 1, l.canal_contato, texto)
        ws.write(i, 2, l.oferta, texto)
        ws.write_number(i, 3, l.assinantes, entrada(INT))
        ws.write_number(i, 4, l.score_medio, entrada(PCT))
        ws.write_number(i, 5, l.saidas_esperadas_60d, entrada(DEC1))
        pos[(l.decisao, l.canal_contato)] = i + 1
    fim = 4 + len(plano)
    ws.write(fim, 0, 'Total de pagantes', negrito)
    ws.write_formula(fim, 3, f'=SUM(D5:D{fim})', formula(INT, bold=True))
    ws.write_formula(fim, 5, f'=SUM(F5:F{fim})', formula(DEC1, bold=True))
    ws.write(fim + 1, 0, 'Confere com os 14.753 pagantes ativos em 30/09 (enunciado, seção 01).', nota)
    ws.write(fim + 3, 0, 'O score é a chance estimada de sair em 60 dias. O controle é sorteado (10% do mensal, 50% do piloto anual) para medir o efeito.', nota)

    zap = f"'Público'!$D${pos[('contatar', 'WhatsApp')]}"
    push = f"'Público'!$D${pos[('contatar', 'push e e-mail')]}"
    cs = f"'Público'!$D${pos[('contatar (piloto)', 'CS')]}"

    # ---------------- Cenários
    ws = wb.add_worksheet('Cenários')
    ws.set_column('A:A', 58)
    ws.set_column('B:D', 15)
    ws.set_column('E:E', 70)
    ws.write('A1', 'Cenários: um ciclo do plano de contato', titulo)
    ws.write('A2', 'Os três cenários mudam só o efeito do desafio no mensal (amarelo). Tudo o mais vem das abas Premissas e Público.', nota)
    ws.write_row('A4', ['', 'Pessimista', 'Base', 'Otimista', 'Como ler'], cab)
    cols = 'BCD'
    row = [5]  # próxima linha (1-based)
    ref = {}

    def linha(chave, rotulo, valores, fmt, explica='', cor='#000000', bold=False, chave_amarela=False):
        n = row[0]
        ws.write(n - 1, 0, rotulo, negrito if bold else texto)
        for j, c in enumerate(cols):
            v = valores(c) if callable(valores) else valores[j]
            if isinstance(v, str):
                ws.write_formula(n - 1, j + 1, v, formula(fmt, cor, bold))
            else:
                ws.write_number(n - 1, j + 1, v, entrada(fmt, chave_amarela))
        ws.write(n - 1, 4, explica, nota)
        ref[chave] = n
        row[0] += 1

    def titulo_secao(t):
        row[0] += 1
        ws.write(row[0] - 1, 0, t, secao)
        row[0] += 1

    R = lambda k, c: f'{c}{ref[k]}'

    titulo_secao('Efeito')
    linha('ef_m', 'Redução da saída no mensal com o desafio (pontos percentuais)', [c[1] for c in CENARIOS], PCT,
          'Campanha de agosto, mensal: −3,5 pp (de −1,0 a −5,9 pp). Uplift_Campanha_Agosto.md', chave_amarela=True)
    linha('ef_a', 'Redução da saída no anual com o piloto de CS (pontos percentuais)', [0, 0, 0], PCT,
          'A campanha não reduziu a saída no anual. O piloto mede o efeito com controle', chave_amarela=True)

    titulo_secao('Público (aba Público)')
    linha('n_zap', 'Mensais contatados por WhatsApp', lambda c: f'={zap}', INT, 'Os 1.500 de maior score, até o teto', VERDE)
    linha('n_push', 'Mensais contatados por push e e-mail', lambda c: f'={push}', INT, 'Demais mensais com renovação ligada', VERDE)
    linha('n_m', 'Total de mensais contatados', lambda c: f'={R("n_zap", c)}+{R("n_push", c)}', INT)
    linha('n_cs', 'Anuais no piloto de CS', lambda c: f'={cs}', INT, 'Renovam em 30 a 60 dias e têm score de 10% ou mais', VERDE)

    titulo_secao('Ganho')
    linha('ev_m', 'Saídas evitadas no mensal', lambda c: f'={R("n_m", c)}*{R("ef_m", c)}', DEC1)
    linha('ev_a', 'Saídas evitadas no anual', lambda c: f'={R("n_cs", c)}*{R("ef_a", c)}', DEC1)
    linha('ev', 'Total de saídas evitadas', lambda c: f'={R("ev_m", c)}+{R("ev_a", c)}', DEC1, bold=True)
    linha('valor', 'Valor retido (margem de 3 meses no mensal; 1 ano no anual)',
          lambda c: f'={R("ev_m", c)}*valor_retido_mensal+{R("ev_a", c)}*margem_anual', REAIS, 'Aula 9', bold=True)

    titulo_secao('Custo')
    linha('c_zap', 'WhatsApp', lambda c: f'={R("n_zap", c)}*custo_whats', REAIS)
    linha('c_push', 'Push e e-mail', lambda c: f'={R("n_push", c)}*custo_push_email', REAIS)
    linha('c_cs', 'CS (piloto do anual)', lambda c: f'={R("n_cs", c)}*custo_cs', REAIS)
    linha('c_ia', 'IA: uma chamada por pessoa contatada (duas variantes)', lambda c: f'=({R("n_m", c)}+{R("n_cs", c)})*custo_ia_msg', REAIS,
          'No CS, a IA escreve o roteiro do atendente')
    linha('c_infra', 'Infraestrutura do app (servidor)', lambda c: '=custo_infra', REAIS, 'Um servidor para o app e o score, por ciclo')
    linha('c_of', 'Oferta (desafio por perfil)', lambda c: f'={R("n_m", c)}*custo_desafio', REAIS, 'Sem custo direto')
    linha('custo', 'Custo total', lambda c: f'=SUM({c}{ref["c_zap"]}:{c}{ref["c_of"]})', REAIS, bold=True)

    titulo_secao('Retorno')
    linha('lucro', 'Resultado (valor retido − custo)', lambda c: f'={R("valor", c)}-{R("custo", c)}', REAIS, bold=True)
    linha('roi', 'ROI (resultado ÷ custo)', lambda c: f'=IFERROR({R("lucro", c)}/{R("custo", c)},0)', VEZES,
          'Quantas vezes o resultado cobre o custo', bold=True)
    linha('cpe', 'Custo por saída evitada', lambda c: f'=IFERROR({R("custo", c)}/{R("ev", c)},0)', REAIS)
    linha('payback', 'Payback (meses de margem para cobrir o custo)',
          lambda c: f'=IFERROR({R("custo", c)}/({R("ev_m", c)}*margem_mensal+{R("ev_a", c)}*margem_anual/12),0)', '0.0',
          'Custo ÷ margem mensal das pessoas que ficaram', bold=True)
    linha('ret_ctrl', 'KPI · Retenção em 60 dias do mensal com renovação ligada, controle', lambda c: '=1-saida60_ligada', PCT,
          'O controle é sorteado entre os mensais com renovação ligada')
    linha('ret_trat', 'KPI · Retenção em 60 dias do mensal com renovação ligada, tratado', lambda c: f'=1-saida60_ligada+{R("ef_m", c)}', PCT,
          'Premissa: o efeito medido sobre um controle com 14,6% de saída vale para uma base de 11,1%')
    linha('custo_mes', 'Custo por mês (ciclo de 2 meses)', lambda c: f'={R("custo", c)}/meses_ciclo', REAIS)
    linha('orc', 'Uso do orçamento de CRM no ciclo', lambda c: f'={R("custo", c)}/(orcamento*meses_ciclo)', PCT,
          'Orçamento de R$ 40 mil por mês × 2 meses do ciclo')
    linha('churn_pp', 'Redução do churn mensal da base (pontos percentuais)', lambda c: f'={R("ev", c)}/meses_ciclo/pagantes', '0.00%',
          'Saídas evitadas por mês ÷ assinantes pagantes')
    linha('churn_novo', 'Churn mensal com o plano', lambda c: f'=churn_2026-{R("churn_pp", c)}', PCT,
          'Métrica do Conselho: 6,6% em 2026 contra 5,6% em 2025', bold=True)
    linha('churn_gap', 'Parte da distância até 2025 que o plano fecha', lambda c: f'={R("churn_pp", c)}/(churn_2026-churn_2025)', PCT)
    linha('v_ltv', 'Valor retido pelo LTV (teto)', lambda c: f'={R("ev_m", c)}*ltv_mensal+{R("ev_a", c)}*margem_anual', REAIS,
          'Se cada pessoa retida ficar a vida média do mensal')
    linha('roi_ltv', 'ROI pelo LTV', lambda c: f'=IFERROR(({R("v_ltv", c)}-{R("custo", c)})/{R("custo", c)},0)', VEZES)

    titulo_secao('Sem o piloto de CS (só o mensal)')
    linha('custo_m', 'Custo do mensal', lambda c: f'={R("custo", c)}-{R("c_cs", c)}-{R("n_cs", c)}*custo_ia_msg', REAIS)
    linha('roi_m', 'ROI do mensal', lambda c: f'=IFERROR(({R("ev_m", c)}*valor_retido_mensal-{R("custo_m", c)})/{R("custo_m", c)},0)', VEZES,
          'O piloto de CS é a maior parte do custo e ainda não tem efeito medido')

    titulo_secao('Efeito mínimo para cada canal se pagar')
    linha('min_push', 'Push e e-mail, mensal', lambda c: '=(custo_push_email+custo_ia_msg)/valor_retido_mensal', '0.00%', 'Custo do contato ÷ valor de uma saída evitada')
    linha('min_zap', 'WhatsApp, mensal', lambda c: '=(custo_whats+custo_ia_msg)/valor_retido_mensal', '0.00%')
    linha('min_cs', 'CS, anual', lambda c: '=(custo_cs+custo_ia_msg)/margem_anual', '0.00%', 'O piloto precisa reduzir a saída do anual nisso para se pagar')

    titulo_secao('Alternativa: cupom de 30% no lugar do desafio (mensal)')
    linha('ef_cup', 'Redução da saída no mensal com o cupom', [0.033, 0.056, 0.080], PCT,
          'Campanha de agosto, mensal: −5,6 pp (de −3,3 a −8,0 pp)', chave_amarela=True)
    linha('resg', 'Parte do público que usa o cupom', [1, 1, 1], PCT,
          'O arquivo não mostra o resgate: 100% é o pior caso', chave_amarela=True)
    linha('custo_cup', 'Custo com cupom (canais, IA e desconto)',
          lambda c: f'={R("custo_m", c)}-{R("c_of", c)}+{R("n_m", c)}*{R("resg", c)}*custo_cupom', REAIS)
    linha('lucro_cup', 'Resultado com cupom', lambda c: f'={R("n_m", c)}*{R("ef_cup", c)}*valor_retido_mensal-{R("custo_cup", c)}', REAIS, bold=True)
    linha('resg_eq', 'Resgate máximo para o cupom empatar com o desafio',
          lambda c: f'=MAX(0,({R("n_m", c)}*{R("ef_cup", c)}*valor_retido_mensal-{R("custo_m", c)}-({R("ev_m", c)}*valor_retido_mensal-{R("custo_m", c)}))/({R("n_m", c)}*custo_cupom))',
          PCT, 'Acima disso, o desafio rende mais que o cupom')
    linha('orc_cup', 'Uso do orçamento de CRM no ciclo, com cupom', lambda c: f'={R("custo_cup", c)}/(orcamento*meses_ciclo)', PCT,
          'Cupom para todos os mensais contatados estoura o orçamento', bold=True)

    ws.freeze_panes(4, 1)

    # ---------------- Plano em ondas
    ondas = pd.read_csv(SAIDA.parent / 'ondas_publico.csv').set_index('onda')
    ws = wb.add_worksheet('Plano em ondas')
    ws.set_column('A:A', 50)
    ws.set_column('B:D', 24)
    ws.set_column('E:E', 15)
    ws.set_column('F:F', 62)
    ws.write('A1', 'Plano em ondas: usar o saldo do orçamento por etapas, de quem é mais fácil de reter para quem é mais difícil', titulo)
    ws.write('A2', 'A onda 1 é o plano da aba Cenários (cenário base). As ondas 2 e 3 começam como piloto (metade em controle) e só '
             'escalam se o efeito medido passar do efeito mínimo para se pagar. Amarelo: premissa a testar.', nota)
    ws.write_row('A4', ['', 'Onda 1 · mensal com renovação ligada', 'Onda 2 · mensal que acabou de desligar',
                        'Onda 3 · anual desligado perto do vencimento', 'Total', 'Como ler'], cab)
    wcol = 'BCD'
    lin = [5]
    rq = {}
    base_c = lambda k: f"='Cenários'!C{ref[k]}"

    def linha_o(chave, rotulo, valores, fmt, explica='', total=None, bold=False, amarela=(), verde=()):
        n = lin[0]
        ws.write(n - 1, 0, rotulo, negrito if bold else texto)
        for j, c in enumerate(wcol):
            v = valores[j]
            if v is None:
                continue
            if isinstance(v, str) and v.startswith('='):
                ws.write_formula(n - 1, j + 1, v, formula(fmt, VERDE if c in verde else '#000000', bold))
            elif isinstance(v, str):
                ws.write(n - 1, j + 1, v, texto)
            else:
                ws.write_number(n - 1, j + 1, v, entrada(fmt, c in amarela))
        if total:
            ws.write_formula(n - 1, 4, total.replace('#', str(n)), formula(fmt, bold=True))
        ws.write(n - 1, 5, explica, nota)
        rq[chave] = n
        lin[0] += 1

    def secao_o(t):
        lin[0] += 1
        ws.write(lin[0] - 1, 0, t, secao)
        lin[0] += 1

    Q = lambda k, c: f'{c}{rq[k]}'
    soma = '=SUM(B#:D#)'

    secao_o('Quem e como')
    linha_o('quem', 'Público', ['Mensais com a renovação ligada (5.513) e piloto do CS no anual (108)',
                                'Mensal que desligou a renovação nos últimos dias, ainda dentro do mês pago',
                                'Anual que já desligou a renovação e vence em até 60 dias'], None)
    linha_o('como', 'Canal e oferta', ['WhatsApp e push com o desafio do perfil; CS no anual',
                                       'WhatsApp no dia seguinte: religue a renovação e ganhe 30% por 3 meses',
                                       'Ligação do CS: religue a renovação e ganhe 1 mês grátis'], None)
    linha_o('facil', 'Por que nesta ordem', ['Ainda não decidiram sair; efeito medido (−3,5 pp)',
                                             'Decidiram há pouco; quase todos saem (99%); precisa de oferta',
                                             'Decidiram há meses; 96% saem; ligação custa R$ 18'], None)

    secao_o('Público por ciclo de 60 dias')
    linha_o('eleg', 'Elegíveis por ciclo', [f"='Cenários'!C{ref['n_m']}+'Cenários'!C{ref['n_cs']}",
                                            float(ondas.loc[2, 'elegiveis_ciclo']), float(ondas.loc[3, 'elegiveis_ciclo'])],
            INT, 'Onda 2: desligamentos de mensais em ago-set/2026. Onda 3: anuais desligados que vencem em 60 dias (30/09). '
                 'saidas/roi/ondas_publico.csv', verde='B')
    linha_o('p_pil', 'Parte tratada no piloto', [None, 0.5, 0.5], PCT, 'A outra metade é o controle sorteado', amarela='CD')
    linha_o('p_esc', 'Parte tratada depois de escalar', [None, 0.9, 0.9], PCT, '10% ficam como controle permanente', amarela='CD')
    linha_o('n_pil', 'Tratados no piloto', [None, f'={Q("eleg", "C")}*{Q("p_pil", "C")}', f'={Q("eleg", "D")}*{Q("p_pil", "D")}'], INT)
    linha_o('n_esc', 'Tratados por ciclo, depois de escalar',
            [f"=B{rq['eleg']}", f'=MIN({Q("eleg", "C")}*{Q("p_esc", "C")},teto_whats*meses_ciclo-\'Cenários\'!C{ref["n_zap"]})',
             f'=MIN({Q("eleg", "D")}*{Q("p_esc", "D")},teto_cs*meses_ciclo-\'Cenários\'!C{ref["n_cs"]})'], INT,
            'Limitado pelas vagas que sobram no teto: WhatsApp 3.000 e CS 600 por ciclo, menos o que a onda 1 usa')

    secao_o('Custo e efeito por pessoa tratada')
    linha_o('c_cont', 'Custo do contato', [None, '=custo_whats', '=custo_cs'], REAIS)
    linha_o('c_of', 'Custo da oferta, para quem religa', [None, '=custo_cupom', '=mes_gratis_anual'], REAIS,
            'Só paga quem religa a renovação, inclusive quem religaria sem contato')
    linha_o('rel', 'Religam sem contato em 60 dias', [None, float(ondas.loc[2, 'religa_sem_contato_60d']),
                                                     float(ondas.loc[3, 'religa_sem_contato_60d'])], PCT,
            'Desligamentos de jul/2025 a jul/2026 (eventos_assinatura.csv). É o que o controle deve mostrar')
    linha_o('v', 'Valor de uma saída evitada', [None, '=valor_retido_mensal', '=margem_anual'], REAIS,
            'Mensal: margem de 3 meses (Aula 9). Anual: margem de um ano')
    linha_o('ef_min', 'Efeito mínimo para se pagar (religação a mais que o controle)',
            [None] + [f'=({Q("c_cont", c)}+custo_ia_msg+{Q("rel", c)}*{Q("c_of", c)})/({Q("v", c)}-{Q("c_of", c)})' for c in 'CD'],
            PCT, 'Regra para escalar: o piloto precisa passar disso', bold=True)
    linha_o('ef', 'Efeito usado para dimensionar (a testar)', [base_c('ef_m'), 0.056, 0.15], PCT,
            'Onda 1: medido. Onda 2: referência do cupom no mensal em agosto (−5,6 pp). Onda 3: meta do piloto; nada medido',
            amarela='CD', verde='B')

    secao_o('Resultado por ciclo, depois de escalar')
    linha_o('ev', 'Saídas evitadas', [base_c('ev')] + [f'={Q("n_esc", c)}*{Q("ef", c)}' for c in 'CD'], DEC1, total=soma, verde='B')
    linha_o('custo', 'Custo', [base_c('custo')] + [f'={Q("n_esc", c)}*({Q("c_cont", c)}+custo_ia_msg+({Q("rel", c)}+{Q("ef", c)})*{Q("c_of", c)})'
                                                   for c in 'CD'], REAIS, total=soma, verde='B')
    linha_o('valor', 'Valor retido', [base_c('valor')] + [f'={Q("ev", c)}*{Q("v", c)}' for c in 'CD'], REAIS, total=soma, verde='B')
    linha_o('roi', 'ROI', [f'=IFERROR(({Q("valor", c)}-{Q("custo", c)})/{Q("custo", c)},0)' for c in wcol], VEZES,
            total='=IFERROR((E{v}-E{c})/E{c},0)'.format(v='{v}', c='{c}'), bold=True)
    linha_o('pp', 'Redução do churn mensal (pontos percentuais)', [f'={Q("ev", c)}/meses_ciclo/pagantes' for c in wcol],
            '0.00%', total=soma, bold=True)
    linha_o('pil', 'Custo do piloto (se falhar, é o que se perde)',
            [None] + [f'={Q("n_pil", c)}*({Q("c_cont", c)}+custo_ia_msg+{Q("rel", c)}*{Q("c_of", c)})' for c in 'CD'], REAIS,
            'Sem efeito, só paga o contato e a oferta de quem religaria de qualquer jeito')

    secao_o('Orçamento e churn com as três ondas')
    linha_o('orc', 'Uso do orçamento de CRM no ciclo', [f'={Q("custo", c)}/(orcamento*meses_ciclo)' for c in wcol], PCT,
            total=soma, bold=True)
    linha_o('saldo', 'Saldo do orçamento no ciclo', [None, None, None], REAIS0,
            'O saldo não é meta de gasto: os tetos de WhatsApp e CS limitam o alcance antes do dinheiro',
            total='=orcamento*meses_ciclo-E{c}')
    linha_o('churn', 'Churn mensal com o plano', [None, None, None], PCT, 'Partindo de 6,6% (jan-set/2026)',
            total='=churn_2026-E{p}', bold=True)
    linha_o('gap', 'Parte da alta desde 2025 que o plano reverte', [None, None, None], PCT,
            total='=E{p}/(churn_2026-churn_2025)')

    secao_o('Etapas e gatilhos')
    linha_o('quando', 'Quando', ['Out-nov/2026 (aprovada)', 'Piloto de meados de nov a meados de jan; escala em jan/2027',
                                 'Piloto em dez/2026, antes do pico de jan/2027 (955 anuais renovam)'], None)
    linha_o('destrava', 'O que destrava o piloto', ['—', 'Semana 6 da onda 1: mais adesão ao desafio no tratado e desligamento igual ou menor que no controle',
                                                     'Piloto do CS da onda 1 sem aumento de desligamento no tratado'], None)
    linha_o('escala', 'Escala se', ['Semana 10: retenção do tratado acima da do controle',
                                    'Religação do tratado menos a do controle acima do efeito mínimo',
                                    'Religação do tratado menos a do controle acima do efeito mínimo'], None)
    linha_o('para', 'Para se', ['Sem diferença na semana 10: volta ao desafio único medido',
                                'Abaixo do mínimo: encerra; a perda é o custo do piloto',
                                'Abaixo do mínimo: encerra; a perda é o custo do piloto'], None)
    # totais que dependem de outras linhas
    for k, fx in [('roi', f'=IFERROR((E{rq["valor"]}-E{rq["custo"]})/E{rq["custo"]},0)'),
                  ('saldo', f'=orcamento*meses_ciclo-E{rq["custo"]}'),
                  ('churn', f'=churn_2026-E{rq["pp"]}'),
                  ('gap', f'=E{rq["pp"]}/(churn_2026-churn_2025)')]:
        fm = {'roi': VEZES, 'saldo': REAIS0, 'churn': PCT, 'gap': PCT}[k]
        ws.write_formula(rq[k] - 1, 4, fx, formula(fm, bold=True))
    for k in ['quem', 'como', 'facil', 'quando', 'destrava', 'escala', 'para']:
        ws.set_row(rq[k] - 1, 42)
    ws.freeze_panes(4, 1)
    wb.close()
    print('Gerada:', SAIDA.relative_to(ROOT))


if __name__ == '__main__':
    main()
