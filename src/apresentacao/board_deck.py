"""Board Deck do plano de retenção: capa, resumo executivo, 7 slides para a diretoria e anexos.

Gera saidas/apresentacao/Vitaliza_Board_Deck.pptx. Os números vêm dos relatórios do grupo, citados no rodapé
de cada slide; as notas de cada slide dizem de qual script e arquivo sai cada número.
Rodar da raiz: python src/apresentacao/board_deck.py
"""
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
SAIDA = ROOT / 'saidas/apresentacao/Vitaliza_Board_Deck.pptx'
TELA = ROOT / 'saidas/apresentacao/app_tela_cliente_real.png'
GRAF_CHURN = ROOT / 'saidas/diagnostico/churn_por_plano_sistema.png'

ESCURO, VERDE, MENTA, TINTA = RGBColor(0x0B, 0x3D, 0x2E), RGBColor(0x00, 0x70, 0x4A), RGBColor(0xE6, 0xF4, 0xEC), RGBColor(0x1A, 0x1F, 0x1C)
CINZA, LINHA, BRANCO = RGBColor(0x5A, 0x66, 0x60), RGBColor(0xC9, 0xD8, 0xCF), RGBColor(0xFF, 0xFF, 0xFF)
CORAL, AREIA, AMARELO = RGBColor(0xB4, 0x3C, 0x12), RGBColor(0xFB, 0xEE, 0xE8), RGBColor(0xFF, 0xF1, 0xA8)
TITULO, CORPO = 'Calibri', 'Calibri'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BRANCO_LAYOUT = prs.slide_layouts[6]


def texto(s, x, y, w, h, conteudo, tam=14, cor=TINTA, negrito=False, alin=PP_ALIGN.LEFT, fonte=CORPO, ancora=MSO_ANCHOR.TOP, nome=None):
    """Caixa de texto. conteudo: str, ou lista de parágrafos; cada parágrafo é str ou lista de (texto, {opções})."""
    caixa = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nome:
        caixa.name = nome
    tf = caixa.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ancora
    paragrafos = conteudo if isinstance(conteudo, list) else [conteudo]
    for i, par in enumerate(paragrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alin
        p.space_after = Pt(6)
        trechos = par if isinstance(par, list) else [(par, {})]
        for t, o in trechos:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name, f.size = o.get('fonte', fonte), Pt(o.get('tam', tam))
            f.bold, f.italic = o.get('negrito', negrito), o.get('italico', False)
            f.color.rgb = o.get('cor', cor)
    return caixa


def caixa(s, x, y, w, h, fundo=MENTA, borda=None, forma=MSO_SHAPE.ROUNDED_RECTANGLE, nome=None):
    r = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        r.adjustments[0] = 0.06
    r.fill.solid()
    r.fill.fore_color.rgb = fundo
    if borda:
        r.line.color.rgb, r.line.width = borda, Pt(1)
    else:
        r.line.fill.background()
    r.shadow.inherit = False
    if nome:
        r.name = nome
    return r


def novo(pergunta, titulo, fonte_txt, numero):
    s = prs.slides.add_slide(BRANCO_LAYOUT)
    texto(s, 0.6, 0.35, 12.1, 0.3, pergunta, tam=12, cor=VERDE, negrito=True, nome='Pergunta')
    texto(s, 0.6, 0.68, 12.1, 0.95, titulo, tam=28, cor=ESCURO, negrito=True, fonte=TITULO, nome='Título')
    texto(s, 0.6, 7.02, 11.4, 0.3, 'Fonte: ' + fonte_txt, tam=9, cor=CINZA, nome='Fonte')
    texto(s, 12.2, 7.02, 0.55, 0.3, str(numero), tam=9, cor=CINZA, alin=PP_ALIGN.RIGHT, nome='Número')
    return s


def tabela(s, x, y, w, linhas, larguras, tam=12, alturas=None, destaque_col0=True, fundo_cab=ESCURO):
    t = s.shapes.add_table(len(linhas), len(linhas[0]), Inches(x), Inches(y), Inches(w), Inches(0.4 * len(linhas))).table
    for j, lw in enumerate(larguras):
        t.columns[j].width = Inches(lw)
    for i, linha in enumerate(linhas):
        if alturas:
            t.rows[i].height = Inches(alturas[i] if isinstance(alturas, list) else alturas)
        for j, valor in enumerate(linha):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            amarelo = isinstance(valor, str) and '[PREENCHER' in valor
            c.fill.fore_color.rgb = fundo_cab if i == 0 else (AMARELO if amarelo else (MENTA if j == 0 and destaque_col0 else BRANCO))
            tf = c.text_frame
            tf.word_wrap = True
            trechos = valor if isinstance(valor, list) else [(valor, {})]
            p = tf.paragraphs[0]
            for k, (txt, o) in enumerate(trechos):
                r = p.add_run() if k or not p.runs else p.runs[0]
                r.text = txt
                f = r.font
                f.name, f.size = CORPO, Pt(o.get('tam', tam))
                f.bold = o.get('negrito', i == 0 or (j == 0 and destaque_col0))
                f.color.rgb = BRANCO if i == 0 else o.get('cor', TINTA)
    return t


def numero_grande(s, x, y, w, valor, rotulo, cor=ESCURO, fundo=MENTA, h=1.55):
    caixa(s, x, y, w, h, fundo=fundo)
    texto(s, x + 0.25, y + 0.18, w - 0.5, 0.7, valor, tam=34, cor=cor, negrito=True, fonte=TITULO)
    texto(s, x + 0.25, y + 0.9, w - 0.5, h - 0.95, rotulo, tam=12, cor=TINTA)


# ------------------------------------------------------------------ capa
CLARO, SUAVE_CAPA = RGBColor(0x9F, 0xE0, 0xC0), RGBColor(0xD8, 0xEF, 0xE3)
s = prs.slides.add_slide(BRANCO_LAYOUT)
caixa(s, 0, 0, 13.333, 7.5, fundo=ESCURO, forma=MSO_SHAPE.RECTANGLE)
caixa(s, 0.9, 1.25, 0.12, 2.6, fundo=CLARO, forma=MSO_SHAPE.RECTANGLE)
texto(s, 1.25, 1.2, 11, 0.4, 'VITALIZA · PLANO DE INTERVENÇÃO DE RISCO (CHURN)', tam=16, cor=CLARO, negrito=True)
texto(s, 1.25, 1.7, 11.2, 1.7, 'Agir antes do cancelamento, em quem a mensagem ainda muda a decisão', tam=40, cor=BRANCO, negrito=True, fonte=TITULO)
texto(s, 1.25, 3.45, 11, 0.5, 'Board Deck para a diretoria · estratégia, ROI e meta de churn', tam=20, cor=SUAVE_CAPA)
caixa(s, 0.9, 4.6, 11.5, 0.02, fundo=CLARO, forma=MSO_SHAPE.RECTANGLE)
texto(s, 0.9, 4.85, 6.5, 0.35, 'GRUPO 8 · INTEGRANTES', tam=12, cor=CLARO, negrito=True)
texto(s, 0.9, 5.25, 6.5, 0.5, 'Gabriel · Gabriela · Rodolfo · Tarsila · Thiago', tam=20, cor=BRANCO, negrito=True)
texto(s, 7.7, 4.85, 4.7, 0.35, 'MBA INTELI · PÓS EM IA E DADOS PARA NEGÓCIOS', tam=12, cor=CLARO, negrito=True)
texto(s, 7.7, 5.25, 4.7, 0.9, ['Módulo 2 · Inteligência de Mercado e Modelagem Preditiva para Crescimento', 'Entrega final · 20/12/2026 · dados até 30/09/2026'], tam=13, cor=SUAVE_CAPA)

# ------------------------------------------------------------------ resumo executivo
s = novo('RESUMO EXECUTIVO — O que propomos à diretoria',
         'Com R$ 1,4 mil por mês, o plano reduz o churn de 6,6% para 5,9%, com ROI de 5,3x',
         'saidas/roi/Vitaliza_ROI.xlsx (abas Cenários e Plano em ondas); ROI_Plano_Retencao.md; Uplift_Campanha_Agosto.md; regra_contato.json. Churn: −0,65 pp sobre 6,6% ≈ −10%; −1,0 pp ≈ −15%.', '')
for i, (v, r, d) in enumerate([
        ('6,6% → 5,9%', 'churn mensal no cenário base', '−0,65 pp, cerca de −10% das saídas. Pessimista: 6,4%; otimista: 5,5%. Com as ondas 2 e 3, se os pilotos passarem: 5,6%, o nível de 2025 (−15%).'),
        ('5,3x', 'ROI por ciclo de 60 dias', 'R$ 14,5 mil de resultado líquido sobre R$ 2,7 mil de custo; payback de meio mês. Pessimista: 0,8x; otimista: 9,6x. Positivo nos três cenários.'),
        ('R$ 1,4 mil', 'por mês, 3,4% do orçamento de CRM', 'R$ 2,7 mil por ciclo, com WhatsApp, push, e-mail, piloto do CS, tokens de IA (R$ 9) e servidor (R$ 137). Cabe nos R$ 40 mil sem cupom.')]):
    x = 0.6 + i * 4.1
    caixa(s, x, 1.75, 3.93, 2.25, fundo=AREIA if i == 0 else MENTA)
    texto(s, x + 0.25, 1.85, 3.5, 0.75, v, tam=34, cor=CORAL if i == 0 else ESCURO, negrito=True, fonte=TITULO)
    texto(s, x + 0.25, 2.6, 3.5, 0.35, r, tam=13, cor=ESCURO, negrito=True)
    texto(s, x + 0.25, 2.98, 3.5, 1.0, d, tam=10.5)
texto(s, 0.6, 4.2, 8.0, 0.35, 'A estratégia em três passos', tam=16, cor=ESCURO, negrito=True)
for i, (n, t, d) in enumerate([
        ('1', 'Quem', '5.513 mensais com a renovação ligada, ordenados pelo score de saída em 60 dias: os 1.500 de maior risco por WhatsApp, os demais por push e e-mail. 108 anuais perto da renovação num piloto do CS.'),
        ('2', 'O quê', 'Um desafio para cada persona (recomeço, ao ar livre, boas-vindas, casa ou academia), com mensagem escrita pela IA a partir da persona, do score e do perfil. Sem desconto.'),
        ('3', 'Como medimos', 'Grupo de controle sorteado (10% do mensal, 50% do piloto). Semana 6: adesão e desligamento da renovação. Semana 10: saída em 60 dias; escalar, trocar a oferta ou parar.')]):
    x = 0.6 + i * 2.75
    caixa(s, x, 4.62, 0.42, 0.42, fundo=VERDE, forma=MSO_SHAPE.OVAL)
    texto(s, x, 4.67, 0.42, 0.35, n, tam=14, cor=BRANCO, negrito=True, alin=PP_ALIGN.CENTER)
    texto(s, x + 0.52, 4.62, 2.1, 0.35, t, tam=13, cor=ESCURO, negrito=True)
    texto(s, x, 5.1, 2.6, 1.8, d, tam=10.5)
caixa(s, 8.95, 4.2, 3.78, 2.7, fundo=ESCURO)
texto(s, 9.2, 4.35, 3.3, 0.35, 'O que pedimos à diretoria', tam=14, cor=RGBColor(0x9F, 0xE0, 0xC0), negrito=True)
texto(s, 9.2, 4.8, 3.35, 2.05, [
    [('Aprovar a onda 1 ', {'negrito': True}), ('(R$ 2,7 mil por ciclo), que usa o único efeito já medido: −3,5 pp no mensal.', {})],
    [('Liberar dois pilotos de religação ', {'negrito': True}), ('para quem já desligou a renovação (ondas 2 e 3), com perda máxima de R$ 5,6 mil se falharem.', {})],
    [('Não usar cupom em massa: ', {'negrito': True}), ('no anual, ele aumentou o desligamento da renovação.', {})]], tam=11, cor=BRANCO)

# ------------------------------------------------------------------ 1. diagnóstico
s = novo('1 · DIAGNÓSTICO — O que está acontecendo e por que agir agora?',
         'Perdemos cerca de 970 assinantes por mês, e 7 em cada 10 saem onde não vemos',
         'enunciado do case v1 (seções 01 e 03); saidas/validacao/validacao.md; conta do grupo: 6,6% × 14.753 e 970 × R$ 118; saidas/diagnostico/decomposicao_alta_churn.csv.', 1)
for i, (v, r) in enumerate([('6,6%', 'churn mensal em 2026, contra 5,6% em 2025; pico de 8,1% em abril'),
                            ('~970', 'assinaturas perdidas por mês (6,6% × 14.753 pagantes)'),
                            ('R$ 115 mil', 'por mês para repor essas saídas, a R$ 118 de CAC cada'),
                            ('70%', 'cancelam pela App Store ou Google Play: a Vitaliza recebe dois avisos, sem o motivo')]):
    numero_grande(s, 0.6 + i * 3.08, 1.85, 2.88, v, r, cor=CORAL if i == 3 else ESCURO, fundo=AREIA if i == 3 else MENTA, h=1.75)
texto(s, 0.6, 3.95, 5.9, 0.4, 'Por que agir agora', tam=18, cor=ESCURO, negrito=True)
texto(s, 0.6, 4.45, 5.9, 2.4, [
    [('A alta tem três explicações prováveis (anexo A5). ', {'negrito': True}), ('Preço do mensal (+0,59 pp), mais anuais no aniversário (+0,51 pp) e falha de GPS no Android (+0,26 pp).', {})],
    [('Esperar o cancelamento é tarde. ', {'negrito': True}), ('Na loja, a decisão chega pronta e sem motivo.', {})],
    [('O Strava disputa o mesmo corredor ', {'negrito': True}), ('com personalização (Athlete Intelligence e a compra do Runna).', {})]], tam=14)
caixa(s, 7.0, 3.95, 5.73, 2.75, fundo=ESCURO)
texto(s, 7.35, 4.2, 5.1, 0.4, 'A pergunta que este deck responde', tam=14, cor=RGBColor(0x9F, 0xE0, 0xC0), negrito=True)
texto(s, 7.35, 4.7, 5.1, 1.9, 'Em quem agir, com qual mensagem e quanto isso rende, dentro dos R$ 40 mil por mês de CRM?', tam=22, cor=BRANCO, negrito=True, fonte=TITULO)

# ------------------------------------------------------------------ 2. quem cancela
s = novo('2 · QUEM CANCELA — O que os dados dizem?',
         'O score aponta onde está o risco; o contrato diz com quem ainda vale falar',
         'saidas/modelo/segmentos_acao.csv (src/modelo/segmentos_acao.py: base de 30/09 e teste de 31/07 com a mesma regra); Uplift_Campanha_Agosto.md.', 2)
C = {'negrito': True, 'cor': CORAL}
tabela(s, 0.6, 1.75, 8.1, [
    ['Segmento de ação', 'Assinantes em 30/09', 'Score médio', 'Saída no teste*', 'Receita mensal', 'Valor × risco · por que sai (hipótese)', 'Decisão'],
    ['1 · Mensal, renovação ligada, maior risco', '1.663', [('27,9%', C)], [('18,7%', C)], 'R$ 66,4 mil', 'Risco alto, valor médio · hábito novo (48% com menos de 90 dias) e mais Android ao ar livre (GPS)', 'WhatsApp (1.500)'],
    ['2 · Mensal, renovação ligada, demais', '4.444', '11,5%', '8,3%', 'R$ 177,3 mil', 'Risco médio, valor médio · preço do mensal', 'Push e e-mail (4.013)'],
    ['3 · Anual a 30–60 dias da renovação, score ≥ 10%', '216', [('20,1%', C)], [('25,0%', C)], 'R$ 5,4 mil', 'Risco alto, valor alto · decide no aniversário do plano', 'Piloto do CS (108)'],
    ['4 · Renovação desligada e demais anuais', '8.430', '8,6%', '9,6%', 'R$ 213,2 mil', 'Decisão já tomada, ou contrato longe da renovação', 'Não contatar na onda 1'],
    [[('Total', {'negrito': True})], [('14.753', {'negrito': True})], '', '', [('R$ 462,3 mil', {'negrito': True})], '', [('5.621 contatos', {'negrito': True})]],
], [1.85, 0.8, 0.7, 0.75, 0.9, 1.85, 1.25], tam=10, alturas=[0.5, 0.55, 0.45, 0.55, 0.55, 0.34])
texto(s, 0.6, 4.95, 8.1, 0.8, ['*Saída em 60 dias no teste de 31/07, com a mesma regra. Valor: anual vale R$ 204,52 de margem no ano; mensal, R$ 89,16 em 3 meses. Hipóteses do anexo A5, a testar. Controle: 10% do mensal e 50% do piloto. Personas no anexo A1b.',
                               'Quem desligou a renovação: 28,6% saíram na janela da campanha (10/08 a 30/09); 32,3% em 60 dias no teste; 96% a 99% entre quem vence nos 60 dias seguintes. Por isso a onda 1 não fala com eles, e as ondas 2 e 3 testam só uma oferta de religação (anexo A6).'], tam=9, cor=CINZA)
texto(s, 0.6, 5.85, 8.1, 0.3, 'O que mudou desde o Artefato 1', tam=13, cor=ESCURO, negrito=True)
texto(s, 0.6, 6.15, 8.1, 0.85, [
    [('Antes: ', {'negrito': True}), ('4 personas de K=5, com um risco que misturava quem já tinha desligado a renovação (452 das 714 saídas).', {})],
    [('Depois (devolutiva de 08/12): ', {'negrito': True}), ('ar livre separado de ambiente fechado, personas classificadas em 30/09, risco medido pelo modelo de 60 dias e contato decidido pelo contrato.', {})]], tam=10)
caixa(s, 9.0, 1.75, 3.73, 5.15, fundo=ESCURO)
texto(s, 9.3, 1.95, 3.2, 0.4, 'Quem recebe contato (Siegel)', tam=15, cor=BRANCO, negrito=True)
texto(s, 9.3, 2.45, 3.2, 4.4, [
    [('Persuadíveis: mensais com renovação ligada. ', {'negrito': True, 'cor': RGBColor(0x9F, 0xE0, 0xC0)}), ('O desafio reduziu a saída em 3,5 pp na campanha. Recebem contato.', {'cor': BRANCO})],
    [('Não acordar: anuais fora do aniversário. ', {'negrito': True, 'cor': RGBColor(0xFF, 0xC9, 0xB0)}), ('O cupom aumentou o desligamento da renovação em 3,5 pp. Ficam sem contato.', {'cor': BRANCO})],
    [('Causa perdida: renovação já desligada. ', {'negrito': True, 'cor': RGBColor(0xFF, 0xC9, 0xB0)}), ('28,6% saíram com ou sem mensagem. As 2.250 pessoas ficam fora do desafio; quem vence em até 60 dias entra só nos pilotos de religação (A6).', {'cor': BRANCO})]], tam=13)

# ------------------------------------------------------------------ 3. personas
s = novo('3 · AS PERSONAS — Quem são, por que saem e o que fazemos com cada uma?',
         'Cinco personas, cinco desafios: agimos antes da decisão de sair',
         'base de 30/09: saidas/modelo/segmentos_para_negocios.csv e score_por_persona.csv; risco: saidas/personas/saida_por_momento.csv (setembro, base de 01/09); Personas_3_4.md; Diagnostico_Causas_Churn.md; Uplift_Campanha_Agosto.md.', 3)
_sp = pd.read_csv(ROOT / 'saidas/modelo/segmentos_para_negocios.csv')
_mom = pd.read_csv(ROOT / 'saidas/personas/saida_por_momento.csv').set_index(['grupo', 'situacao']).pct_saida
_tot = _sp.groupby('persona').assinantes.sum()
_men = _sp[_sp.plano.eq('mensal')].groupby('persona').assinantes.sum()
_ctt = _sp[_sp.grupo_teste.eq('tratado')].pivot_table(index='persona', columns='canal_contato', values='assinantes', aggfunc='sum', fill_value=0)
_pct = lambda v: f'{v:.1f}'.replace('.', ',') + '%'
_mil = lambda v: f'{int(v):,}'.replace(',', '.')
CARTOES = [
    ('Esporádicos ao ar livre', 'AGIR AGORA', CORAL,
     'Treinam pouco e quase sempre ao ar livre.',
     'Frequência baixa demais para justificar o plano; a falha de GPS no Android piora o treino ao ar livre.',
     'Desafio ao ar livre, com data e meta.'),
    ('Novos', 'AGIR NO COMEÇO', CORAL,
     'Recém-chegados, ainda formando o hábito.',
     'Hábito ainda não formado; 21% das saídas vêm de cobrança recusada.',
     'Desafio de boas-vindas nos primeiros 30 dias e nova tentativa de cobrança com aviso.'),
    ('Treino em ambiente fechado', 'AGIR NO MENSAL', VERDE,
     'Maior grupo: treinam em casa ou na academia.',
     'Preço: o mensal subiu de R$ 34,90 para R$ 39,90 em março.',
     'Desafio em casa ou na academia no mensal. O anual fica sem contato, para não acordar.'),
    ('Frequentes ao ar livre', 'PROTEGER SEM CUPOM', VERDE,
     'Os mais fiéis: treinam muito, ao ar livre.',
     'Preço do mensal; o risco aparece quando o treino cai.',
     'Desafio ao ar livre só no mensal. Anual só no piloto do CS.'),
    ('Sem treino', 'SÓ PILOTO', CINZA,
     'Pagam sem usar: nenhum treino em 2 meses.',
     'A decisão já foi tomada: metade desligou a renovação antes de setembro.',
     'Fora do desafio em massa, porque lembrar pode acordar. Piloto do CS e religação nas ondas 2 e 3 (A6).'),
]
W, GAP = 2.35, 0.095
for i, (nome, prio, cor_p, quem, porque, acao) in enumerate(CARTOES):
    x = 0.6 + i * (W + GAP)
    caixa(s, x, 1.72, W, 4.78, fundo=MENTA)
    caixa(s, x, 1.72, W, 0.36, fundo=cor_p, forma=MSO_SHAPE.RECTANGLE)
    texto(s, x + 0.12, 1.76, W - 0.24, 0.3, prio, tam=10, cor=BRANCO, negrito=True)
    texto(s, x + 0.12, 2.15, W - 0.24, 0.55, nome, tam=14, cor=ESCURO, negrito=True, fonte=TITULO)
    mens = 100 * _men.get(nome, 0) / _tot[nome]
    plano_txt = f' · {int(100 - mens)}% no anual' if mens < 1 else f' · {mens:.0f}% no mensal'
    texto(s, x + 0.12, 2.72, W - 0.24, 0.5, [[(f'{_mil(_tot[nome])} assinantes', {'negrito': True}), (plano_txt, {})], [(quem, {})]], tam=9.5)
    r_m = _mom.get((nome, 'mensal')); r_a = _mom.get((nome, 'anual no aniversário'))
    risco = []
    if pd.notna(r_m) and _men.get(nome, 0) > 50:
        risco.append([('Mensal: ', {'negrito': True}), (f'{_pct(r_m)} saem por mês', {})])
    if pd.notna(r_a):
        risco.append([('Anual: ', {'negrito': True}), (f'{_pct(r_a)} não renovam no aniversário', {})])
    texto(s, x + 0.12, 3.45, W - 0.24, 0.3, 'RISCO (SETEMBRO)', tam=8.5, cor=VERDE, negrito=True)
    texto(s, x + 0.12, 3.68, W - 0.24, 0.55, risco, tam=9.5)
    texto(s, x + 0.12, 4.42, W - 0.24, 0.3, 'POR QUE SAI (HIPÓTESE)', tam=8.5, cor=CORAL, negrito=True)
    texto(s, x + 0.12, 4.64, W - 0.24, 0.75, porque, tam=9.5)
    texto(s, x + 0.12, 5.38, W - 0.24, 0.3, 'O QUE FAZEMOS', tam=8.5, cor=VERDE, negrito=True)
    c = _ctt.loc[nome]
    canais = ' · '.join(f'{rot} {_mil(c.get(col, 0))}' for rot, col in [('WhatsApp', 'WhatsApp'), ('push/e-mail', 'push e e-mail'), ('CS', 'CS')] if c.get(col, 0))
    texto(s, x + 0.12, 5.6, W - 0.24, 0.9, [[(acao, {})], [(f'{_mil(c.sum())} contatos', {'negrito': True}), (f' ({canais})', {})]], tam=9.5)
texto(s, 0.6, 6.58, 12.13, 0.42, [[('Comprovado pelos dados: ', {'negrito': True, 'cor': VERDE}), ('as taxas de saída de setembro e o efeito do desafio no mensal (−3,5 pp na campanha de agosto). ', {}),
                                  ('A testar, com grupo de controle: ', {'negrito': True, 'cor': CORAL}), ('as causas de cada persona e o desafio de cada uma.', {})]], tam=10)

# ------------------------------------------------------------------ 4. as duas apostas
s = novo('4 · AS DUAS APOSTAS — O que cada caminho entrega?',
         'A tela do site cobre parte das saídas; o contato antecipado alcança os dois canais de pagamento',
         'enunciado do case v1 (saídas de jun. a set.: 2.271 pela loja, 1.118 pelo site); Modelo_Preditivo.md; Uplift_Campanha_Agosto.md; saidas/roi/Vitaliza_ROI.xlsx.', 4)
tabela(s, 0.6, 1.8, 12.13, [
    ['', 'A · Agir no cancelamento (tela do site)', 'B · Agir antes, com o score de 60 dias'],
    ['Impacto financeiro', 'Sem dado de reversão na tela. Para igualar o B (cerca de 97 saídas evitadas por mês), precisaria reverter 35% das ~280 saídas mensais pelo site, com oferta paga (premissa do grupo)',
     '193 saídas evitadas por ciclo de 60 dias no cenário base: R$ 17,2 mil retidos para R$ 2,7 mil de custo (ROI de 5,3x)'],
    ['Alcance', '30% das saídas (1.118 de 3.389): só quem paga pelo site. Na loja, a Vitaliza recebe dois avisos, sem motivo',
     'Assinantes nos dois canais: 5.513 mensais e 108 anuais por ciclo, respeitando os tetos de 1.500 WhatsApp e 300 CS'],
    ['Risco', 'A pessoa já decidiu: quem desligou a renovação saiu 28,6% com ou sem mensagem. A oferta vira desconto para quem já ia sair',
     'Contatar quem ficaria (no WhatsApp, 18,7% saem contra 11,1% do mensal; AUC de 0,66) e acordar o anual (cupom: +3,5 pp de desligamento)'],
    ['Frente ao Strava', 'Reativo: disputa a saída pelo preço', 'Personalização antes da decisão: um desafio por perfil, o terreno de Athlete Intelligence e Runna'],
], [2.2, 4.97, 4.96], tam=13, alturas=[0.45, 1.05, 0.85, 1.05, 0.7])
texto(s, 0.6, 6.3, 12.1, 0.55, 'O slide compara; a escolha está no próximo. Os números de B vêm do modelo e da campanha de agosto; o de A é premissa, porque não há dado de reversão na tela de cancelamento.', tam=12, cor=CINZA)

# ------------------------------------------------------------------ 5. recomendação
s = novo('5 · A RECOMENDAÇÃO — O que propomos?',
         'Recomendamos agir antes (Caminho B), começando pelos mensais com a renovação ligada',
         'saidas/modelo/corte_contatavel.csv (teste de 31/07, só o público que recebe contato); segmentos_para_negocios.csv (persona × canal); corte_referencia.csv (score ≥ 50% e 600 maiores, base toda); regra_contato.json; Uplift_Campanha_Agosto.md.', 5)
for i, (n, t, d) in enumerate([('1', 'É onde a ação funcionou: ', 'o desafio reduziu a saída do mensal em 3,5 pp (de 1,0 a 5,9 pp, 95%).'),
                                 ('2', 'Abrange os dois canais: ', 'site e lojas; a tela de cancelamento só alcança o site.'),
                                 ('3', 'Cabe no orçamento: ', 'R$ 2,7 mil por ciclo de 60 dias, cerca de R$ 1,4 mil por mês (3,4% do CRM).')]):
    y = 1.72 + i * 0.46
    caixa(s, 0.6, y + 0.04, 0.36, 0.36, fundo=VERDE, forma=MSO_SHAPE.OVAL)
    texto(s, 0.6, y + 0.07, 0.36, 0.3, n, tam=12, cor=BRANCO, negrito=True, alin=PP_ALIGN.CENTER)
    texto(s, 1.08, y, 4.95, 0.48, [[(t, {'negrito': True}), (d, {})]], tam=11)
# Quem recebe o quê: o segmento escolhe quem e o canal; a persona escolhe a oferta e a mensagem.
_seg = pd.read_csv(ROOT / 'saidas/modelo/segmentos_para_negocios.csv')
_trat = _seg[_seg.grupo_teste.eq('tratado')].pivot_table(index='persona', columns='canal_contato', values='assinantes', aggfunc='sum', fill_value=0)
_ofertas = {'Sem treino': 'Recomeço', 'Esporádicos ao ar livre': 'Ao ar livre', 'Novos': 'Boas-vindas',
            'Frequentes ao ar livre': 'Ao ar livre', 'Treino em ambiente fechado': 'Casa ou academia'}
_n = lambda v: f'{int(v):,}'.replace(',', '.') if v else '—'
texto(s, 0.6, 3.1, 5.45, 0.45, [[('Quem recebe o quê. ', {'negrito': True, 'cor': ESCURO}),
                                 ('O segmento decide quem e por qual canal; a persona decide o desafio e a mensagem escrita pela IA.', {})]], tam=10.5)
_linhas = [['Persona', 'Desafio', 'WhatsApp', 'Push/e-mail', 'CS*', 'Total']]
for _p in ['Sem treino', 'Esporádicos ao ar livre', 'Novos', 'Frequentes ao ar livre', 'Treino em ambiente fechado']:
    _r = _trat.loc[_p]
    _linhas.append([_p, _ofertas[_p], _n(_r.get('WhatsApp', 0)), _n(_r.get('push e e-mail', 0)), _n(_r.get('CS', 0)), _n(_r.sum())])
_linhas.append(['Total', '—', _n(_trat.get('WhatsApp').sum()), _n(_trat.get('push e e-mail').sum()), _n(_trat.get('CS').sum()), _n(_trat.values.sum())])
tabela(s, 0.6, 3.58, 5.45, _linhas, [1.75, 1.2, 0.75, 0.85, 0.4, 0.5], tam=9, alturas=0.235)
texto(s, 0.6, 5.47, 5.45, 0.35, '*CS: anual a 30–60 dias da renovação, com plano personalizado ou pausa. Sem treino e Esporádicos quase não entram: a maioria já desligou a renovação. A mensagem usa persona, score e perfil (anexo A2).', tam=8, cor=CINZA)
caixa(s, 6.2, 1.8, 6.53, 2.75, fundo=MENTA)
texto(s, 6.5, 1.95, 6.0, 0.4, 'O corte (threshold)', tam=15, cor=ESCURO, negrito=True)
texto(s, 6.5, 2.4, 6.0, 2.1, [
    [('Um corte por canal. ', {'negrito': True}), ('WhatsApp: score de cerca de 20% ou mais, os 1.500 maiores do mensal com renovação ligada. Push e e-mail: os demais mensais com renovação ligada. CS: anual a 30–60 dias da renovação com score de 10% ou mais.', {})],
    [('Usamos metade da capacidade de WhatsApp do ciclo ', {'negrito': True}), ('porque o efeito do canal não foi medido; se ele vencer o push na semana 6, o 2º mês usa as outras 1.500. 10% do mensal e 50% do piloto ficam em controle.', {})]], tam=12)
tabela(s, 6.2, 4.7, 6.53, [
    ['Corte (teste de 31/07)', 'Contatados', 'Saíram', 'Recall', 'Lift'],
    ['WhatsApp: score ≥ 20%', '1.500', '18,7%', '45,9%', '1,7x'],
    ['CS: score ≥ 10%', '236', '25,0%', '81,9%', '1,6x'],
], [1.95, 1.1, 1.05, 1.0, 1.43], tam=11, alturas=0.34, destaque_col0=True)
texto(s, 6.2, 5.75, 6.53, 0.45, 'Medido só em quem recebe contato. Nesse público a AUC é 0,66; o 0,926 da base toda é puxado por quem já desligou a renovação (anexo A1).', tam=10, cor=CINZA)
texto(s, 0.6, 5.86, 5.4, 0.28, 'Marcos das 10 semanas', tam=11.5, cor=ESCURO, negrito=True)
for i, (sem, txt) in enumerate([('Semana 2', 'Plano no ar: WhatsApp, push e e-mail e piloto do CS, com controle sorteado'),
                                  ('Semana 6', 'Leitura antecipada: entrada no desafio e desligamento, tratado × controle'),
                                  ('Semana 10', 'Saída em 60 dias, tratado × controle: escalar, trocar a oferta ou parar')]):
    texto(s, 0.6, 6.14 + i * 0.27, 1.0, 0.27, sem, tam=10, cor=VERDE, negrito=True)
    texto(s, 1.6, 6.14 + i * 0.27, 4.45, 0.27, txt, tam=10)
texto(s, 6.2, 6.25, 6.53, 0.7, [[('A melhor objeção: ', {'negrito': True, 'cor': CORAL}), ('"por que não contatar só os 600 maiores scores, com 97,7% de precisão?" Porque 96% deles já tinham desligado a renovação, e a campanha não recuperou esse grupo: prever não é persuadir.', {})]], tam=12)

# ------------------------------------------------------------------ 6. plano e métricas
s = novo('6 · PLANO E MÉTRICAS — Quanto custa, quanto volta e como acompanhamos?',
         'O plano custa R$ 2,7 mil por ciclo (R$ 1,4 mil por mês) e se paga nos três cenários',
         'saidas/roi/Vitaliza_ROI.xlsx (uplift: campanha de agosto; valor: margem de R$ 29,72 × 3 meses, Aula 9; IA: R$ 0,0016 por chamada; servidor: US$ 12 por mês); regra_contato.json.', 6)
tabela(s, 0.6, 1.75, 7.4, [
    ['Segmento', 'Sinal de risco', 'Gatilho', 'Canal', 'Oferta (D4)', 'Prazo de resposta', 'Base'],
    ['Mensal, 1.500 maiores scores', 'Score ≥ 20%, renovação ligada', 'Entrar no top 1.500 do retrato', 'WhatsApp', 'Desafio do perfil', 'Adesão em 2 semanas; saída em 60 dias', [('P', {'negrito': True})]],
    ['Demais mensais, renovação ligada', 'Score < 20%, renovação ligada', 'Retrato de 60 dias', 'Push e e-mail (4.013)', 'Ar livre · casa ou academia · boas-vindas · recomeço', 'Adesão em 2 semanas; saída em 60 dias', [('M', {'negrito': True})]],
    ['Anual a 30–60 dias da renovação', 'Score ≥ 10%', 'Faltar 60 dias para renovar', 'CS, piloto (108)', 'Plano personalizado ou pausa de até 60 dias', 'Desligamento em 30 dias; renovação', [('T', {'negrito': True})]],
    ['Renovação desligada; anual fora da janela', 'Renovação desligada ou anual longe do aniversário', '—', 'Sem contato na onda 1', 'Ondas 2 e 3: só piloto (A6)', '—', [('M', {'negrito': True})]],
], [1.3, 1.15, 1.0, 0.9, 1.3, 1.25, 0.5], tam=9, alturas=[0.34, 0.6, 0.72, 0.6, 0.6])
texto(s, 0.6, 4.7, 7.4, 0.35, 'Base do efeito. M: medido na campanha de agosto (−3,5 pp no mensal; nenhum efeito em quem desligou). P: premissa (o efeito do push vale no WhatsApp; o desafio por perfil vale o desafio único). T: a testar, com efeito zero no ROI.', tam=9, cor=CINZA)
texto(s, 0.6, 5.12, 7.4, 0.35, 'Como acompanhamos', tam=14, cor=ESCURO, negrito=True)
texto(s, 0.6, 5.45, 7.4, 1.55, [
    [('Uplift: ', {'negrito': True}), ('saída em 60 dias, tratado × controle, por segmento e por oferta.', {})],
    [('Sinais antecipados: ', {'negrito': True}), ('entrada no desafio e desligamento da renovação.', {})],
    [('Retenção em 60 dias do mensal com renovação ligada: ', {'negrito': True}), ('88,9% no controle; meta de 92,4% no tratado (cenário base).', {})],
    [('Churn mensal da base: ', {'negrito': True}), ('de 6,6% para 5,9% no cenário base, dois terços da distância até os 5,6% de 2025.', {})],
    [('Próximas etapas (anexo A6): ', {'negrito': True}), ('com o saldo, as ondas 2 e 3 entram como piloto e só escalam acima do efeito mínimo; na semana 10, sem diferença, o plano para.', {})]], tam=10)
cd = CategoryChartData()
cd.categories = ['Pessimista (−1,0 pp)', 'Base (−3,5 pp)', 'Otimista (−5,9 pp)']
cd.add_series('ROI', (0.8, 5.3, 9.6))
g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(8.3), Inches(1.65), Inches(4.43), Inches(3.05), cd).chart
g.has_legend = False
g.has_title = True
g.chart_title.text_frame.text = 'ROI por cenário (vezes o custo)'
g.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
g.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
pl = g.plots[0]
pl.gap_width = 60
pl.has_data_labels = True
pl.data_labels.number_format, pl.data_labels.number_format_is_linked = '0.0"x"', False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size, pl.data_labels.font.bold = Pt(12), True
pl.series[0].format.fill.solid()
pl.series[0].format.fill.fore_color.rgb = VERDE
g.value_axis.visible = False
g.value_axis.has_major_gridlines = False
g.category_axis.tick_labels.font.size = Pt(10)
tabela(s, 8.3, 4.85, 4.43, [
    ['', 'Pess.', 'Base', 'Otim.'],
    ['Saídas evitadas', '55', '193', '325'],
    ['Valor retido', 'R$ 4,9 mil', 'R$ 17,2 mil', 'R$ 29,0 mil'],
    ['Payback (meses)', '1,7', '0,5', '0,3'],
], [1.55, 0.95, 0.98, 0.95], tam=11, alturas=0.36)
texto(s, 8.3, 6.35, 4.43, 0.6, 'Custo igual nos três: R$ 2.730 por ciclo de 60 dias, com R$ 1.944 do piloto do CS (efeito zero) e R$ 137 de servidor.', tam=10, cor=CINZA)

# ------------------------------------------------------------------ 7. riscos
s = novo('7 · RISCOS — O que pode dar errado e qual é o plano B?',
         'Escolhemos os quatro riscos que atacam as premissas do ROI: efeito, público e modelo',
         'saidas/roi/Vitaliza_ROI.xlsx (cenário pessimista); Uplift_Campanha_Agosto.md (+3,5 pp de desligamento no anual com cupom); Modelo_Preditivo.md (score de 16,4% contra 11,1% observados no mensal); corte_contatavel.csv.', 7)
tabela(s, 0.6, 1.75, 12.13, [
    ['Risco', 'Impacto em R$', 'Sinal de alerta', 'Plano B'],
    ['Efeito menor que o medido: o desafio por perfil e o WhatsApp são premissas (slide 6)', 'Valor retido cai de R$ 17,2 mil para R$ 4,9 mil (ROI de 0,8x)',
     'Semana 6: entrada no desafio e desligamento iguais aos do controle', 'Voltar ao desafio único medido em agosto; levar o WhatsApp para push'],
    ['Acordar quem estava quieto: anual lembrado de cancelar', 'A campanha encontrou +3,5 pp de desligamento da renovação com cupom no anual (intenção de sair, não saída efetiva)',
     'Mais desligamentos no tratado que no controle do piloto', 'Não extrapolar para perda efetiva; manter o piloto controlado e o anual fora da janela sem contato'],
    ['Modelo erra no mensal: AUC de 0,66, score acima do real', 'Até R$ 600 por ciclo em WhatsApp para quem ficaria, e 1.500 contatos do teto',
     'Saída do grupo do WhatsApp igual à do push', 'Sortear o WhatsApp entre os mensais e medir; retreinar com o resultado'],
    ['O modelo envelhece: o treino de 2026 tem choques pontuais (preço e GPS)', 'Contatos fora de quem ia sair; o ROI cai junto com a precisão',
     'AUC do retrato seguinte abaixo de 0,60 no mensal', 'Retreinar a cada retrato de 60 dias, com a saída observada'],
], [3.2, 3.15, 2.85, 2.93], tam=12, alturas=[0.42, 0.95, 0.95, 0.85, 0.85])
texto(s, 0.6, 6.0, 12.1, 0.9, [[('Por que estes e não outros: ', {'negrito': True}), ('cada um derruba uma premissa do ROI. Os 3,5 pp foram medidos sobre um controle com 14,6% de saída; o público do plano sai 11,1%. O teto do CRM é respeitado pelo desenho. A demonstração limita os campos enviados à IA, mas isso, por si só, não comprova conformidade com a LGPD: uma operação real exige validação de base legal, governança, acesso e retenção.', {})],
    [('Fora desta entrega: ', {'negrito': True}), ('o objetivo 5 do case, medir se texto e imagem (posts, chamados de suporte e mapas de calor) melhoram a previsão. Do texto, o modelo usa só o objetivo declarado no cadastro (Modelo_Preditivo.md, limites).', {})]], tam=10)

# ------------------------------------------------------------------ anexos
s = prs.slides.add_slide(BRANCO_LAYOUT)
caixa(s, 0, 0, 13.333, 7.5, fundo=ESCURO, forma=MSO_SHAPE.RECTANGLE)
texto(s, 0.9, 2.4, 11, 1.0, 'Anexos', tam=44, cor=BRANCO, negrito=True, fonte=TITULO)
texto(s, 0.9, 3.5, 11, 2.5, ['A1 · O modelo: comparação, matriz de confusão e corte', 'A1b · As cinco personas em 30/09', 'A2 · Três clientes reais e a mensagem do app',
                             'A3 · Diário de decisões (Anexo A do guia)', 'A4 · Registro de uso de IA (Anexo B do guia)',
                             'A5 · Por que o churn subiu em 2026', 'A6 · Plano em ondas: como usar o saldo do orçamento',
                             'Planilha do ROI com fórmulas: saidas/roi/Vitaliza_ROI.xlsx'], tam=16, cor=RGBColor(0xD8, 0xEF, 0xE3))

s = novo('A1 · O MODELO', 'A regressão logística empata com os modelos de árvore e explica o risco de cada pessoa',
         'docs/relatorios/Modelo_Preditivo.md; saidas/modelo/comparacao_modelos.csv e precisao_recall_por_corte.csv. Treino: retrato de 31/05; teste: 31/07 (14.032 assinantes, 1.469 saídas).', 'A1')
tabela(s, 0.6, 1.75, 7.3, [
    ['Modelo', 'AUC (teste)', 'AUC-PR', 'Precisão*', 'Recall*'],
    ['Regressão logística (escolhida)', '0,926', '0,741', '55,6%', '68,1%'],
    ['Random Forest', '0,926', '0,741', '56,3%', '69,0%'],
    ['Boosting', '0,923', '0,725', '55,2%', '67,7%'],
    ['Árvore de decisão', '0,912', '0,703', '53,1%', '65,0%'],
    ['Regra: renovação desligada', '0,688', '0,238', '31,7%', '38,8%'],
], [2.9, 1.1, 1.0, 1.15, 1.15], tam=12, alturas=0.4)
texto(s, 0.6, 4.25, 7.3, 0.3, '*Nos 1.800 maiores riscos da base toda, só para comparar os modelos; o corte do plano, por canal, está no slide 5.', tam=10, cor=CINZA)
tabela(s, 0.6, 4.7, 7.3, [
    ['Recorte do teste', 'Assinantes', 'Saíram', 'AUC'],
    ['Renovação desligada', '2.344', '32,3%', '0,992'],
    ['Anual que renova em 60 dias, ligada', '800', '11,5%', '0,763'],
    ['Mensal com renovação ligada', '5.511', '11,1%', '0,658'],
], [3.4, 1.3, 1.3, 1.3], tam=12, alturas=0.4)
tabela(s, 8.3, 1.75, 4.43, [
    ['Matriz nos 1.800', 'Saiu', 'Ficou'],
    ['No topo', '1.001', '799'],
    ['Fora do topo', '468', '11.764'],
], [1.75, 1.34, 1.34], tam=12, alturas=0.42)
texto(s, 8.3, 3.25, 4.43, 3.6, [
    [('O que mais pesa: ', {'negrito': True}), ('plano e momento da renovação (queda de 0,311 na AUC), renovação desligada (0,096) e frequência de treino (0,014).', {})],
    [('Onde erra: ', {'negrito': True}), ('409 das 468 saídas fora do topo são mensais com renovação ligada, que saem sem aviso forte nos dados.', {})],
    [('A AUC de 0,926 é puxada por quem já desligou a renovação. ', {'negrito': True}), ('No público contatado (mensal, renovação ligada) ela é 0,66; nos 1.500 do WhatsApp, 281 saíram e 1.219 ficaram.', {})],
    [('Por isso o ROI usa a saída observada no teste, ', {'negrito': True}), ('e não o score: no mensal, o score médio é 16,4% e a saída foi 11,1%.', {})]], tam=11)

s = novo('A1b · AS PERSONAS', 'As cinco personas de 30/09 recebem cada uma o seu desafio; o canal vem do score e do contrato',
         'saidas/modelo/score_por_persona.csv (src/modelo/pontuar.py, base de 30/09); saidas/segmentacao/migracao_0109_3009.csv (src/segmentacao/classificar_3009.py); Personas_3_4.md (saída de setembro, base de 01/09).', 'A1b')
tabela(s, 0.6, 1.75, 12.13, [
    ['Persona', 'Assinantes em 30/09', 'Score médio', 'Risco alto (≥ 20%)', 'Recebem contato', 'Oferta (D4)', 'Saída em set.*'],
    ['Sem treino', '1.073', [('18,4%', C)], '232', '28', 'Desafio de recomeço', [('70,0%', C)]],
    ['Esporádicos ao ar livre', '2.399', [('14,9%', C)], '428', '508', 'Desafio ao ar livre', [('22,4%', C)]],
    ['Novos', '1.893', '14,6%', '558', '1.043', 'Desafio de boas-vindas', '7,9%'],
    ['Frequentes ao ar livre', '4.506', '10,4%', '790', '1.999', 'Desafio ao ar livre', '5,5%'],
    ['Treino em ambiente fechado', '4.882', '9,1%', '352', '2.043', 'Desafio em casa ou na academia', '7,8%'],
    [[('Total', {'negrito': True})], [('14.753', {'negrito': True})], '', [('2.360', {'negrito': True})], [('5.621', {'negrito': True})], '', ''],
], [2.55, 1.45, 1.15, 1.45, 1.35, 2.83, 1.35], tam=12, alturas=0.44)
texto(s, 0.6, 5.0, 12.13, 1.8, [
    [('Classificação de 30/09: ', {'negrito': True}), ('o mesmo K-Means de 01/09 (mesmos centros e padronização), aplicado a agosto e setembro. 81% dos assinantes antigos ficaram no mesmo grupo; dos 1.148 que entraram em setembro, 1.133 caíram em Novos.', {})],
    [('*Saída em setembro na base de 01/09: ', {'negrito': True}), ('anual no mês do aniversário do plano, mensal no mês. A oferta muda por persona; o canal não: ele depende do score, do plano e da renovação.', {})]], tam=12, cor=CINZA)

s = novo('A2 · TRÊS CLIENTES REAIS', 'Três clientes de 30/09 mostram como o score e o contrato decidem o contato',
         'dados/processados/modelo/score_3009.parquet (IDs do data room, fora do Git); corte do WhatsApp: saidas/modelo/segmentos_acao.csv; prompt: src/app/mensagem.py; tela: saidas/apresentacao/app_tela_cliente_real.png.', 'A2')
tabela(s, 0.6, 1.75, 7.4, [
    ['Cliente', 'Persona · situação', 'Score', 'Decisão e oferta'],
    ['u_5e8497a6', 'Esporádicos ao ar livre · mensal, renovação ligada, 18 dias sem treinar', '25,5%: acima do corte do WhatsApp (19,5%)', 'WhatsApp · desafio ao ar livre'],
    ['u_eeeda003', 'Treino em ambiente fechado · mensal, renovação ligada', '15,8%: abaixo do corte do WhatsApp', 'Push e e-mail · desafio em casa ou na academia'],
    ['u_8278ddf9', 'Novos · mensal, assina há 9 dias, renovação já desligada', '99,4%: risco máximo', 'Não contatar: a mensagem não mudou esse grupo em agosto'],
], [1.2, 2.4, 1.9, 1.9], tam=10, alturas=[0.38, 0.72, 0.62, 0.72])
caixa(s, 0.6, 4.4, 7.4, 2.05, fundo=MENTA)
texto(s, 0.8, 4.5, 7.0, 2.35, [
    [('O que entrou no prompt para o cliente u_5e8497a6: ', {'negrito': True}), ('persona Esporádicos ao ar livre · risco alto · score de 26% · plano mensal · até 1 treino por semana nos últimos 30 dias, menos que no mês anterior · objetivo: bem-estar · oferta: desafio ao ar livre · WhatsApp, até 300 caracteres.', {})],
    [('Mensagem gerada para este cliente (variante A, dentro das regras do app): ', {'negrito': True}),
     ('"Que tal um passo pequeno esta semana? O desafio ao ar livre tem 6 semanas de corrida, pedal ou caminhada, no seu ritmo. Abra o app e escolha o primeiro treino."', {'cor': ESCURO})],
    [('Escrita pela IA no Claude Code com o prompt do app (src/app/mensagem.py), sem chamada à API, como as demais mensagens do app. A tela ao lado é o app rodando numa cópia local com este cliente; a amostra pública continua sintética.', {'cor': CINZA})]], tam=10)
s.shapes.add_picture(str(TELA), Inches(8.3), Inches(1.75), height=Inches(5.15))

s = novo('A3 · DIÁRIO DE DECISÕES', 'Oito decisões que definem o plano, da devolutiva de 08/12 à revisão de 17/12',
         'docs/relatorios/Diario_Decisoes.md (alternativas, evidência e quem decidiu em cada entrada); decisoes.md para as decisões de limpeza.', 'A3')
tabela(s, 0.6, 1.75, 12.13, [
    ['Data', 'Decisão', 'Escolha', 'Alternativa descartada', 'Evidência'],
    ['08/12', 'Personas', 'Ar livre × ambiente fechado; risco pelo modelo', 'K=5 do Artefato 1', 'Devolutiva da etapa 1'],
    ['12/12', 'Efeito da campanha', 'Uplift por sorteio (ITT, 14.120)', 'Comparar quem abriu a mensagem', 'Só o sorteio separa efeito de seleção'],
    ['12/12', 'CS no anual', 'Piloto com controle, efeito zero no ROI', 'Contar o anual como ganho', 'Revisão do PR 6; cupom acordou o anual'],
    ['16–17/12', 'Uso da API de IA', 'Mensagens salvas no app', 'Chamar a API a cada mensagem', 'Orientação do Prof. Cesar (Tecnologia)'],
    ['17/12', 'D1 · Quando agir', 'Antes, pelo score (B)', 'No cancelamento (A)', 'A alcança 30% das saídas'],
    ['17/12', 'D2 · Renovação desligada', 'Sem desafio na onda 1; religação só em piloto (A6)', 'Ligação do CS para todos', '28,6% saem com ou sem mensagem'],
    ['17/12', 'D4 · Oferta', 'Um desafio por perfil', 'Mesmo desafio para todos', 'Rubrica penaliza oferta única'],
    ['17/12', 'Corte e KPI', 'Medidos no público contatado', 'Base toda (AUC 0,926)', '96% dos 600 maiores já desligaram'],
], [1.0, 2.2, 3.05, 2.9, 2.98], tam=11, alturas=0.46)

s = novo('A4 · REGISTRO DE USO DE IA', 'A IA propôs; o grupo manteve, mudou ou descartou, e registrou o motivo',
         'PRs 11 a 16 (descrições, revisões e commits com "Co-Authored-By: Claude"); docs/relatorios/Registro_Uso_IA.md.', 'A4')
tabela(s, 0.6, 1.75, 12.13, [
    ['Ferramenta · uso', 'O que a IA propôs', 'O que o grupo fez', 'Motivo'],
    ['Claude Code (Opus 5.5) · modelo e regra de contato', 'Corte pela capacidade do CRM: 1.500 WhatsApp e 300 CS', 'Manteve; PR 11 aprovado na revisão', 'Os tetos do case limitam o alcance, não o score'],
    ['Claude Code · amostra pública do app', 'Assinantes reais, sem ID e com valores arredondados', 'Descartou: trocou por dados sintéticos', 'Revisão do PR 12 achou linhas únicas na amostra'],
    ['Claude Code · mensagens', 'Gerar pela API do Claude Haiku 5.5', 'Mudou: mensagens escritas no Claude Code e salvas no app', 'O Prof. Cesar dispensou a API; o prompt é o mesmo'],
    ['Claude Code · simulador', 'Tirar a cobrança recusada, com peso de sinal trocado', 'Manteve, sem retreinar o modelo', 'Só 238 casos no treino'],
    ['Claude Code · decisões D1 a D4', 'Desafio de recomeço para Sem treino', 'Manteve (17/12)', 'Desafio longo é demais para quem está parado'],
    ['Claude Code · ROI e deck', 'Corte de referência de 50% para comparar com o adotado', 'Manteve como referência no anexo', 'Sem registro da frase de 24/11, a comparação usa dados do teste'],
    ['Claude Code · revisão de 17/12', 'Medir o corte e o KPI só no público contatado; personas de 30/09', 'Manteve; ROI sem mudança', 'Na base toda, precisão e AUC ficavam infladas'],
    ['Claude Code · mensagem do cliente real (A2)', 'Escrever a mensagem do u_5e8497a6 com o prompt do app e capturar a tela numa cópia local', 'Manteve; a amostra pública segue sintética', 'O guia pede a mensagem de um dos três clientes'],
], [3.0, 3.2, 3.1, 2.83], tam=10, alturas=[0.4, 0.55, 0.55, 0.55, 0.5, 0.5, 0.55, 0.55, 0.55])

s = novo('A5 · POR QUE O CHURN SUBIU', 'Três choques explicam a alta de 1,0 pp: preço do mensal, mais anuais no aniversário e o GPS do Android',
         'saidas/diagnostico/decomposicao_alta_churn.csv e evidencias.csv (src/diagnostico/causas_churn.py): cada mês de 2026 contra o mesmo mês de 2025, de janeiro a setembro.', 'A5')
tabela(s, 0.6, 1.75, 12.13, [
    ['Causa', 'Peso na alta', 'O que os dados mostram', 'Resposta'],
    ['Preço do mensal: R$ 34,90 → R$ 39,90 em 01/03', '+0,59 pp (747 saídas)', 'A saída do mensal sobe de março a maio no Android e no iOS, com pico de 14,5% em abril', 'Próximo reajuste com aviso e preço mantido para quem religar'],
    ['Mais anuais chegando ao aniversário', '+0,51 pp (643)', 'Não renovam 44% no aniversário, como em 2025 (43%); há mais anuais vendidos desde meados de 2024', 'Onda 3 antes de jan/2027 (955 renovações)'],
    ['Falha de GPS no Android em maio e junho', '+0,26 pp (331)', '16% dos treinos no app sem GPS; chamados técnicos de 20 para 383 por mês, 67% sem solução', 'Fechar os chamados e testar a versão antes de publicar'],
    ['Ajudaram: menos mensais na base; ago-set abaixo de 2025', '−0,45 pp (−570)', 'Quem sairia pelo preço saiu antes; a base tem mais anuais, que saem menos fora do aniversário', '—'],
], [3.0, 1.75, 4.48, 2.9], tam=11, alturas=[0.38, 0.6, 0.6, 0.6, 0.6])
s.shapes.add_picture(str(GRAF_CHURN), Inches(0.6), Inches(4.75), height=Inches(2.2))
texto(s, 5.85, 4.8, 6.9, 2.1, [
    [('Não é causa: ', {'negrito': True}), ('falha de pagamento (7,8% das saídas em 2025, 6,9% em 2026) e canal de aquisição (mesma mistura nos dois anos). A renovação do anual subiu só 0,09 pp.', {})],
    [('A pesquisa engana: ', {'negrito': True}), ('"preço" é o motivo mais marcado, mas 52% dos comentários falam de objetivo cumprido ("já fiz a prova") e nenhum fala de preço. Assinar por um objetivo é o churn de fundo; a resposta é de produto: o próximo objetivo.', {})],
    [('Limite: ', {'negrito': True}), ('associação no tempo, não prova de causa; a pesquisa cobre só o site, desde 01/06.', {})]], tam=11)
s.notes_slide.notes_text_frame.text = ('Onde está cada número. Decomposição: src/diagnostico/causas_churn.py -> saidas/diagnostico/decomposicao_alta_churn.csv '
    '(painel de src/diagnostico/painel_churn.py). Evidências (preço cobrado, GPS, chamados, pesquisa, renovação do anual): saidas/diagnostico/evidencias.csv. '
    'Renovações de jan/2027: saidas/roi/renovacoes_anual_por_mes.csv.')

s = novo('A6 · PLANO EM ONDAS', 'O saldo financia duas ondas a mais, em piloto: cada uma só escala se pagar a si mesma',
         'saidas/roi/Vitaliza_ROI.xlsx, aba Plano em ondas; públicos e taxas de base: saidas/roi/ondas_publico.csv (src/roi/ondas_publico.py).', 'A6')
tabela(s, 0.6, 1.75, 12.13, [
    ['', 'Onda 1 · já aprovada', 'Onda 2 · mensal que acabou de desligar', 'Onda 3 · anual desligado perto do vencimento'],
    ['Por que nesta ordem', 'Ainda não decidiram sair; efeito medido', 'Decidiram há pouco; 99% saem', 'Decidiram há meses; 96% saem; ligação custa R$ 18'],
    ['Canal e oferta', 'WhatsApp e push com o desafio; CS no anual', 'WhatsApp: religue a renovação e ganhe 30% por 3 meses', 'CS: religue a renovação e ganhe 1 mês grátis'],
    ['Público por ciclo', '5.621', '730 (657 depois de escalar)', '533 (480, no teto do CS)'],
    ['Efeito para se pagar', 'Medido: −3,5 pp', '1,9 pp a mais de religação que o controle', '10,6 pp a mais de religação que o controle'],
    ['Custo por ciclo', 'R$ 2.730', 'R$ 1.984 (piloto: R$ 368)', 'R$ 10.886 (piloto: R$ 5.199)'],
    ['Churn mensal, se escalar', '−0,65 pp', '−0,12 pp (com 5,6 pp de efeito)', '−0,24 pp (com 15 pp de efeito)'],
    ['Quando e o que destrava', 'Out-nov/2026', 'Meados de nov, se a semana 6 da onda 1 mostrar mais adesão e desligamento igual ou menor', 'Dez/2026, se o piloto do CS não aumentar o desligamento'],
], [2.4, 2.6, 3.55, 3.58], tam=11, alturas=[0.4, 0.45, 0.55, 0.42, 0.45, 0.42, 0.42, 0.62])
for i, (v, r) in enumerate([('R$ 15,6 mil', 'por ciclo com as três ondas: 19,5% do CRM; saldo de R$ 64 mil'),
                            ('5,6%', 'churn mensal se as três escalarem, o nível de 2025 (hoje 6,6%)'),
                            ('R$ 5,6 mil', 'perda máxima se os dois pilotos falharem: o plano para na hora')]):
    numero_grande(s, 0.6 + i * 4.1, 5.65, 3.9, v, r, h=1.3)
s.notes_slide.notes_text_frame.text = ('Onde está cada número. Tudo na aba Plano em ondas de saidas/roi/Vitaliza_ROI.xlsx: efeito mínimo = '
    '(contato + IA + religação sem contato x oferta) / (valor da saída evitada - oferta); 5,6 pp é o efeito do cupom no mensal em agosto e 15 pp é meta, '
    'ambos a testar. Fora do CRM, sem custo de campanha: aviso de reajuste, teste de versão no Android e o próximo objetivo para quem cumpriu a meta (anexo A5).')


# ------------------------------------------------------------------ notas: onde está cada número
ONDE = {
    1: 'Resumo dos números: churn de 6,6% para 5,9% (−0,65 pp; cenários de 6,4% a 5,5%), ROI de 0,8x/5,3x/9,6x, payback, R$ 2.730 por ciclo, tokens de R$ 8,83 e servidor de R$ 137: src/roi/planilha.py -> saidas/roi/Vitaliza_ROI.xlsx (aba Cenários) e ROI_Plano_Retencao.md. 5,6% com as três ondas e perda máxima de R$ 5,6 mil: aba Plano em ondas. −3,5 pp: Uplift_Campanha_Agosto.md.',
    4: 'Assinantes, % mensal e contatos por persona (base de 30/09): src/modelo/pontuar.py -> saidas/modelo/segmentos_para_negocios.csv. Risco por persona: src/personas/personas_3_4.py -> saidas/personas/saida_por_momento.csv (setembro, base de 01/09). 21% das saídas dos Novos por falha de pagamento e 49% do Sem treino com renovação desligada: Personas_3_4.md. Preço e GPS como causas: Diagnostico_Causas_Churn.md (hipóteses).',
    2: 'Churn de 6,6% e 5,6%, saídas de jun. a set. e base de 14.753: src/validacao/recalculo_valores.py -> saidas/validacao/validacao.md. 970 = 6,6% x 14.753; R$ 115 mil = 970 x R$ 118 de CAC (enunciado, seção 03). 70% pela loja: enunciado, seção 01.',
    3: 'Segmentos, assinantes, score, saída no teste e receita: src/modelo/segmentos_acao.py -> saidas/modelo/segmentos_acao.csv. 32,3% da renovação desligada: saidas/modelo/erros_por_recorte.csv. 96% e 99% de quem vence em 60 dias: saidas/roi/ondas_publico.csv. 3,5 pp e 28,6%: Uplift_Campanha_Agosto.md. Valor: margem de R$ 204,52 (anual) e R$ 89,16 (mensal), aba Premissas de Vitaliza_ROI.xlsx. Hipóteses de causa: anexo A5 (src/diagnostico/causas_churn.py); perfil do segmento 1 contra o 2 em score_3009.parquet: 48% contra 23% com menos de 90 dias de casa, 41% contra 30% no Google Play, 70% contra 46% de treinos ao ar livre.',
    5: 'Saídas pela loja e pelo site: validacao.md. 193 saídas evitadas, R$ 17,2 mil e ROI: src/roi/planilha.py -> saidas/roi/Vitaliza_ROI.xlsx, aba Cenários. Precisão e AUC: Modelo_Preditivo.md.',
    6: 'Corte no público contatado (1.500 com 18,7%, recall 45,9%, lift 1,7x; CS com 25,0%; AUC 0,66): src/modelo/corte_contatavel.py -> saidas/modelo/corte_contatavel.csv. 96% dos 600 maiores (578): src/modelo/corte_referencia.py -> saidas/modelo/corte_referencia.csv. R$ 1,4 mil e 3,4%: Vitaliza_ROI.xlsx. Regra: src/modelo/regra_contato.json. Tabela persona × canal (só tratados, sem o controle): src/modelo/pontuar.py -> saidas/modelo/segmentos_para_negocios.csv; ofertas por persona em regra_contato.json.',
    7: 'Todos os números: saidas/roi/Vitaliza_ROI.xlsx (aba Cenários; premissas com fonte na aba Premissas), inclusive retenção de 88,9% e 92,4% (base de 11,1%: corte_contatavel.csv) e churn de 6,6% para 5,9%. Público por canal: saidas/modelo/plano_contato.csv.',
    8: 'Cenário pessimista: Vitaliza_ROI.xlsx. +3,5 pp de desligamento com cupom e controle com 14,6%: Uplift_Campanha_Agosto.md. Score de 16,4% contra 11,1%: Modelo_Preditivo.md e corte_contatavel.csv.',
}
for i, txt in ONDE.items():
    prs.slides[i].notes_slide.notes_text_frame.text = 'Onde está cada número. ' + txt

SAIDA.parent.mkdir(parents=True, exist_ok=True)
prs.save(SAIDA)
print('Gerado:', SAIDA.relative_to(ROOT), '|', len(prs.slides), 'slides')
