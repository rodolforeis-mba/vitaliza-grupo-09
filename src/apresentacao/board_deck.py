"""Board Deck do plano de retenção: 6 slides para o Conselho e anexos.

Gera saidas/apresentacao/Vitaliza_Board_Deck.pptx. Os números vêm dos relatórios do grupo, citados no rodapé
de cada slide. Campos que só o grupo pode preencher aparecem em amarelo, com [PREENCHER].
Rodar da raiz: python src/apresentacao/board_deck.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
SAIDA = ROOT / 'saidas/apresentacao/Vitaliza_Board_Deck.pptx'
TELA = ROOT / 'saidas/apresentacao/app_tela_whatsapp.png'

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
s = prs.slides.add_slide(BRANCO_LAYOUT)
caixa(s, 0, 0, 13.333, 7.5, fundo=ESCURO, forma=MSO_SHAPE.RECTANGLE)
texto(s, 0.9, 1.5, 11, 0.4, 'VITALIZA · CONSELHO DE ADMINISTRAÇÃO · PLANO DE RETENÇÃO OUT–NOV 2026', tam=14, cor=RGBColor(0x9F, 0xE0, 0xC0), negrito=True)
texto(s, 0.9, 2.1, 11.4, 2.2, 'Agir antes do cancelamento, em quem a mensagem ainda muda a decisão', tam=44, cor=BRANCO, negrito=True, fonte=TITULO)
texto(s, 0.9, 4.45, 11, 1.0, ['Recomendação: Caminho B, com score de 60 dias, um desafio por perfil e grupo de controle.',
                              'Custo de R$ 2,7 mil por ciclo, 6,8% do orçamento de CRM; ROI de 5,3x no cenário base.'], tam=18, cor=RGBColor(0xD8, 0xEF, 0xE3))
texto(s, 0.9, 6.3, 11.5, 0.6, 'Grupo 8 · MBA Inteli · dados até 30/09/2026', tam=12, cor=RGBColor(0x9F, 0xE0, 0xC0))

# ------------------------------------------------------------------ 1. diagnóstico
s = novo('1 · DIAGNÓSTICO — O que está acontecendo e por que agir agora?',
         'Perdemos cerca de 970 assinantes por mês, e 7 em cada 10 saem onde não vemos',
         'enunciado do case v1 (seções 01 e 03); saidas/validacao/validacao.md; conta do grupo: 6,6% × 14.753 e 970 × R$ 118.', 1)
for i, (v, r) in enumerate([('6,6%', 'churn mensal em 2026, contra 5,6% em 2025; pico de 8,1% em abril'),
                            ('~970', 'assinaturas perdidas por mês (6,6% × 14.753 pagantes)'),
                            ('R$ 115 mil', 'por mês para repor essas saídas, a R$ 118 de CAC cada'),
                            ('70%', 'cancelam pela App Store ou Google Play: a Vitaliza recebe dois avisos, sem o motivo')]):
    numero_grande(s, 0.6 + i * 3.08, 1.85, 2.88, v, r, cor=CORAL if i == 3 else ESCURO, fundo=AREIA if i == 3 else MENTA, h=1.75)
texto(s, 0.6, 3.95, 5.9, 0.4, 'Por que agir agora', tam=18, cor=ESCURO, negrito=True)
texto(s, 0.6, 4.45, 5.9, 2.4, [
    [('O churn subiu sem causa conhecida. ', {'negrito': True}), ('A pesquisa de saída teve 353 respostas para 3.389 saídas (cerca de 10%).', {})],
    [('Esperar o cancelamento é tarde. ', {'negrito': True}), ('Na loja, a decisão chega pronta e sem motivo.', {})],
    [('O Strava disputa o mesmo corredor ', {'negrito': True}), ('com personalização (Athlete Intelligence e a compra do Runna).', {})]], tam=14)
caixa(s, 7.0, 3.95, 5.73, 2.75, fundo=ESCURO)
texto(s, 7.35, 4.2, 5.1, 0.4, 'A pergunta que este deck responde', tam=14, cor=RGBColor(0x9F, 0xE0, 0xC0), negrito=True)
texto(s, 7.35, 4.7, 5.1, 1.9, 'Em quem agir, com qual mensagem e quanto isso rende, dentro dos R$ 40 mil por mês de CRM?', tam=22, cor=BRANCO, negrito=True, fonte=TITULO)

# ------------------------------------------------------------------ 2. quem cancela
s = novo('2 · QUEM CANCELA — O que os dados dizem?',
         'O score aponta onde está o risco; o contrato diz com quem ainda vale falar',
         'saidas/modelo/score_por_persona.csv (score de 30/09, 14.753 pagantes); docs/relatorios/Personas_3_4.md (saída e receita de setembro, base de 01/09); Uplift_Campanha_Agosto.md.', 2)
C = {'negrito': True, 'cor': CORAL}
tabela(s, 0.6, 1.75, 8.1, [
    ['Persona', 'Assinantes em 30/09', 'Score médio', 'Risco alto (≥ 20%)', 'Recebem contato', 'Saída em set.*', 'Receita mensal*'],
    ['Sem treino', '1.007', [('17,0%', C)], '206', '38', [('70,0%', C)], 'R$ 27,7 mil'],
    ['Esporádicos ao ar livre', '2.427', [('15,5%', C)], '431', '536', [('22,4%', C)], 'R$ 74,2 mil'],
    ['Novos', '1.656', '14,8%', '455', '885', '7,9%', 'R$ 59,5 mil'],
    ['Novo em setembro', '1.148', '13,0%', '304', '625', '—', '—'],
    ['Frequentes ao ar livre', '4.002', '10,0%', '647', '1.698', '5,5%', 'R$ 131,8 mil'],
    ['Treino em ambiente fechado', '4.513', '8,9%', '317', '1.839', '7,8%', 'R$ 148,7 mil'],
    [[('Total', {'negrito': True})], [('14.753', {'negrito': True})], '', [('2.360', {'negrito': True})], [('5.621', {'negrito': True})], '', ''],
], [2.05, 1.0, 0.85, 0.95, 1.0, 1.1, 1.15], tam=11, alturas=0.38)
texto(s, 0.6, 4.88, 8.1, 0.5, '*Base de 01/09: anual no mês do aniversário do plano, mensal no mês. Novo em setembro não tinha um mês completo. Fora do aniversário, o anual quase não sai (8 de 7.652).', tam=10, cor=CINZA)
texto(s, 0.6, 5.4, 8.1, 0.4, 'O que mudou desde o Artefato 1', tam=15, cor=ESCURO, negrito=True)
texto(s, 0.6, 5.8, 8.1, 1.15, [
    [('Antes: ', {'negrito': True}), ('4 personas de K=5, com um risco que misturava quem já tinha desligado a renovação (452 das 714 saídas).', {})],
    [('Depois (devolutiva de 08/12): ', {'negrito': True}), ('ar livre separado de ambiente fechado, risco medido pelo modelo de 60 dias e contato decidido pelo contrato.', {})]], tam=12)
caixa(s, 9.0, 1.75, 3.73, 5.15, fundo=ESCURO)
texto(s, 9.3, 1.95, 3.2, 0.4, 'Quem recebe contato (Siegel)', tam=15, cor=BRANCO, negrito=True)
texto(s, 9.3, 2.45, 3.2, 4.4, [
    [('Persuadíveis: mensais com renovação ligada. ', {'negrito': True, 'cor': RGBColor(0x9F, 0xE0, 0xC0)}), ('O desafio reduziu a saída em 3,5 pp na campanha. Recebem contato.', {'cor': BRANCO})],
    [('Não acordar: anuais fora do aniversário. ', {'negrito': True, 'cor': RGBColor(0xFF, 0xC9, 0xB0)}), ('O cupom aumentou o desligamento da renovação em 3,5 pp. Ficam sem contato.', {'cor': BRANCO})],
    [('Causa perdida: renovação já desligada. ', {'negrito': True, 'cor': RGBColor(0xFF, 0xC9, 0xB0)}), ('28,6% saíram com ou sem mensagem. As 2.250 pessoas ficam sem contato.', {'cor': BRANCO})]], tam=13)

# ------------------------------------------------------------------ 3. as duas apostas
s = novo('3 · AS DUAS APOSTAS — O que cada caminho entrega?',
         'A tela do site cobre parte das saídas; o contato antecipado alcança os dois canais de pagamento',
         'enunciado do case v1 (saídas de jun. a set.: 2.271 pela loja, 1.118 pelo site); Modelo_Preditivo.md; Uplift_Campanha_Agosto.md; saidas/roi/Vitaliza_ROI.xlsx.', 3)
tabela(s, 0.6, 1.8, 12.13, [
    ['', 'A · Agir no cancelamento (tela do site)', 'B · Agir antes, com o score de 60 dias'],
    ['Impacto financeiro', 'Sem dado de reversão na tela. Para igualar o B (cerca de 97 saídas evitadas por mês), precisaria reverter 35% das ~280 saídas mensais pelo site, com oferta paga (premissa do grupo)',
     '193 saídas evitadas por ciclo de 60 dias no cenário base: R$ 17,2 mil retidos para R$ 2,7 mil de custo (ROI de 5,3x)'],
    ['Alcance', '30% das saídas (1.118 de 3.389): só quem paga pelo site. Na loja, a Vitaliza recebe dois avisos, sem motivo',
     'Assinantes nos dois canais: 5.513 mensais e 108 anuais por ciclo, respeitando os tetos de 1.500 WhatsApp e 300 CS'],
    ['Risco', 'A pessoa já decidiu: quem desligou a renovação saiu 28,6% com ou sem mensagem. A oferta vira desconto para quem já ia sair',
     'Contatar quem ficaria (precisão de 55,6% no topo; AUC de 0,66 no mensal) e acordar o anual (cupom: +3,5 pp de desligamento)'],
    ['Frente ao Strava', 'Reativo: disputa a saída pelo preço', 'Personalização antes da decisão: um desafio por perfil, o terreno de Athlete Intelligence e Runna'],
], [2.2, 4.97, 4.96], tam=13, alturas=[0.45, 1.05, 0.85, 1.05, 0.7])
texto(s, 0.6, 6.3, 12.1, 0.55, 'O slide compara; a escolha está no próximo. Os números de B vêm do modelo e da campanha de agosto; o de A é premissa, porque não há dado de reversão na tela de cancelamento.', tam=12, cor=CINZA)

# ------------------------------------------------------------------ 4. recomendação
s = novo('4 · A RECOMENDAÇÃO — O que propomos?',
         'Recomendamos agir antes (Caminho B), começando pelos mensais com a renovação ligada',
         'Modelo_Preditivo.md (teste de 31/07: AUC 0,926; precisão e recall nos 1.800 maiores riscos); score_teste e base_teste (578 dos 600 maiores scores); regra_contato.json; Uplift_Campanha_Agosto.md.', 4)
for i, (n, t, d) in enumerate([('1', 'É onde a ação funcionou', 'O desafio reduziu a saída do mensal em 3,5 pp (de 1,0 a 5,9 pp, 95%).'),
                                 ('2', 'Abrange os dois canais', 'Inclui assinantes que pagam pelo site e pelas lojas; a tela de cancelamento só alcança o site.'),
                                 ('3', 'Cabe no orçamento', 'R$ 2,7 mil por ciclo: 6,8% dos R$ 40 mil de CRM.')]):
    y = 1.8 + i * 0.95
    c = caixa(s, 0.6, y, 0.55, 0.55, fundo=VERDE, forma=MSO_SHAPE.OVAL)
    texto(s, 0.6, y + 0.1, 0.55, 0.4, n, tam=16, cor=BRANCO, negrito=True, alin=PP_ALIGN.CENTER)
    texto(s, 1.35, y, 4.6, 0.85, [[(t, {'negrito': True, 'tam': 15})], [(d, {'tam': 12})]])
caixa(s, 6.2, 1.8, 6.53, 2.75, fundo=MENTA)
texto(s, 6.5, 1.95, 6.0, 0.4, 'O corte (threshold)', tam=15, cor=ESCURO, negrito=True)
texto(s, 6.5, 2.4, 6.0, 2.1, [
    [('Pela capacidade do mês, não por um número fixo. ', {'negrito': True}), ('Os 1.500 maiores scores do mensal recebem WhatsApp; os demais mensais com renovação ligada, push e e-mail; anuais a 30–60 dias da renovação com score de 10% ou mais entram no piloto do CS (108).', {})],
    [('No teste, os 1.800 maiores riscos tiveram precisão de 55,6% e recall de 68,1%. ', {'negrito': True}), ('10% do mensal e 50% do piloto ficam em controle.', {})]], tam=12)
tabela(s, 6.2, 4.7, 6.53, [
    ['Corte (teste de 31/07)', 'Contatados', 'Precisão', 'Recall', 'Já desligaram'],
    ['Referência: score ≥ 50%', '836', '94,7%', '53,9%', '781 (93%)'],
    ['Adotado: 1.800 maiores', '1.800', '55,6%', '68,1%', '781 (43%)'],
], [1.85, 1.1, 1.05, 1.0, 1.53], tam=11, alturas=0.36, destaque_col0=True)
texto(s, 6.2, 5.85, 6.53, 0.35, 'Os 964 contatos a mais do corte adotado são todos de quem ainda tem a renovação ligada, onde a mensagem funciona.', tam=10, cor=CINZA)
texto(s, 0.6, 4.75, 5.4, 0.4, 'Marcos das 10 semanas', tam=15, cor=ESCURO, negrito=True)
for i, (sem, txt) in enumerate([('Semana 2', 'Plano no ar: WhatsApp, push e e-mail e piloto do CS, com controle sorteado'),
                                  ('Semana 6', 'Leitura antecipada: entrada no desafio e desligamento da renovação, tratado × controle'),
                                  ('Semana 10', 'Saída em 60 dias, tratado × controle: escalar, trocar a oferta ou parar')]):
    texto(s, 0.6, 5.2 + i * 0.58, 1.25, 0.5, sem, tam=12, cor=VERDE, negrito=True)
    texto(s, 1.85, 5.2 + i * 0.58, 4.1, 0.55, txt, tam=12)
texto(s, 6.2, 6.25, 6.53, 0.7, [[('A melhor objeção: ', {'negrito': True, 'cor': CORAL}), ('"por que não contatar só os 600 maiores scores, com 97,7% de precisão?" Precisão de previsão não é o mesmo que persuasão: quem já desligou a renovação não foi recuperado na campanha.', {})]], tam=12)

# ------------------------------------------------------------------ 5. plano e métricas
s = novo('5 · PLANO E MÉTRICAS — Quanto custa, quanto volta e como acompanhamos?',
         'O plano custa R$ 2,7 mil por ciclo e se paga nos três cenários',
         'saidas/roi/Vitaliza_ROI.xlsx (uplift: campanha de agosto; valor: margem de R$ 29,72 × 3 meses, Aula 9; IA: R$ 0,0016 por chamada; servidor: US$ 12 por mês); regra_contato.json.', 5)
tabela(s, 0.6, 1.75, 7.4, [
    ['Segmento', 'Canal', 'Oferta (decisão D4)'],
    ['Mensal, 1.500 maiores scores', 'WhatsApp', 'Desafio do perfil'],
    ['Demais mensais, renovação ligada', 'Push e e-mail (4.013)', 'Ar livre · casa ou academia · boas-vindas · recomeço'],
    ['Anual a 30–60 dias da renovação, score ≥ 10%', 'CS, piloto (108)', 'Plano personalizado ou pausa de até 60 dias'],
    ['Renovação desligada; anual fora da janela', 'Sem contato', '—'],
], [2.75, 1.75, 2.9], tam=11, alturas=[0.4, 0.5, 0.62, 0.62, 0.5])
texto(s, 0.6, 4.55, 7.4, 0.4, 'Como acompanhamos', tam=15, cor=ESCURO, negrito=True)
texto(s, 0.6, 4.95, 7.4, 2.0, [
    [('Uplift: ', {'negrito': True}), ('saída em 60 dias, tratado × controle, por segmento e por oferta.', {})],
    [('Sinais antecipados: ', {'negrito': True}), ('entrada no desafio e desligamento da renovação.', {})],
    [('Retenção em 60 dias do mensal: ', {'negrito': True}), ('85,3% no controle; meta de 88,8% no tratado (cenário base).', {})],
    [('Payback e custo por saída evitada, ', {'negrito': True}), ('contra a planilha.', {})],
    [('Reavaliação na semana 10: ', {'negrito': True}), ('se o tratado não sair menos que o controle, o plano para.', {})]], tam=12)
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
texto(s, 8.3, 6.35, 4.43, 0.6, 'Custo igual nos três: R$ 2.730, com R$ 1.944 do piloto do CS (efeito zero) e R$ 137 de servidor do app.', tam=10, cor=CINZA)

# ------------------------------------------------------------------ 6. riscos
s = novo('6 · RISCOS — O que pode dar errado e qual é o plano B?',
         'Escolhemos os quatro riscos que atacam as premissas do ROI: efeito, público e modelo',
         'saidas/roi/Vitaliza_ROI.xlsx (cenário pessimista); Uplift_Campanha_Agosto.md (+3,5 pp de desligamento no anual com cupom); Modelo_Preditivo.md (score de 16,4% contra 11,1% observados no mensal).', 6)
tabela(s, 0.6, 1.75, 12.13, [
    ['Risco', 'Impacto em R$', 'Sinal de alerta', 'Plano B'],
    ['Efeito menor que o medido: o desafio por perfil e o WhatsApp não foram testados', 'Valor retido cai de R$ 17,2 mil para R$ 4,9 mil (ROI de 0,8x)',
     'Semana 6: entrada no desafio e desligamento iguais aos do controle', 'Voltar ao desafio único medido em agosto; levar o WhatsApp para push'],
    ['Acordar quem estava quieto: anual lembrado de cancelar', 'A campanha encontrou +3,5 pp de desligamento da renovação com cupom no anual (intenção de sair, não saída efetiva)',
     'Mais desligamentos no tratado que no controle do piloto', 'Não extrapolar para perda efetiva; manter o piloto controlado e o anual fora da janela sem contato'],
    ['Modelo erra no mensal: AUC de 0,66, score acima do real', 'Até R$ 600 por ciclo em WhatsApp para quem ficaria, e 1.500 contatos do teto',
     'Saída do grupo do WhatsApp igual à do push', 'Sortear o WhatsApp entre os mensais e medir; retreinar com o resultado'],
    ['Churn de 2026 sem causa conhecida: o modelo envelhece', 'Contatos fora de quem ia sair; o ROI cai junto com a precisão',
     'AUC do retrato seguinte abaixo de 0,60 no mensal', 'Retreinar a cada retrato de 60 dias, com a saída observada'],
], [3.2, 3.15, 2.85, 2.93], tam=12, alturas=[0.42, 0.95, 0.95, 0.85, 0.85])
texto(s, 0.6, 6.0, 12.1, 0.9, [[('Por que estes e não outros: ', {'negrito': True}), ('cada um derruba uma premissa do ROI. O teto do CRM é respeitado pelo desenho. A demonstração limita os campos enviados à IA, mas isso, por si só, não comprova conformidade com a LGPD: uma operação real exige validação de base legal, governança, acesso e retenção.', {})]], tam=12)

# ------------------------------------------------------------------ anexos
s = prs.slides.add_slide(BRANCO_LAYOUT)
caixa(s, 0, 0, 13.333, 7.5, fundo=ESCURO, forma=MSO_SHAPE.RECTANGLE)
texto(s, 0.9, 2.4, 11, 1.0, 'Anexos', tam=44, cor=BRANCO, negrito=True, fonte=TITULO)
texto(s, 0.9, 3.5, 11, 2.5, ['A1 · O modelo: comparação, matriz de confusão e corte', 'A2 · Três clientes reais e a mensagem do app',
                             'A3 · Diário de decisões (Anexo A do guia)', 'A4 · Registro de uso de IA (Anexo B do guia)',
                             'Planilha do ROI com fórmulas: saidas/roi/Vitaliza_ROI.xlsx'], tam=18, cor=RGBColor(0xD8, 0xEF, 0xE3))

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
texto(s, 0.6, 4.25, 7.3, 0.3, '*Nos 1.800 maiores riscos, a capacidade do mês.', tam=10, cor=CINZA)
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
    [('Por isso o ROI usa a saída observada no teste, ', {'negrito': True}), ('e não o score: no mensal, o score médio é 16,4% e a saída foi 11,1%.', {})]], tam=12)

s = novo('A2 · EXEMPLOS SINTÉTICOS', 'Três situações ilustrativas mostram como a regra decide quem contatar — sem dados reais', 
         'Regra de contato e personas do projeto; tela da demonstração com dados sintéticos. Os casos abaixo são exemplos didáticos, não registros de assinantes.', 'A2')
tabela(s, 0.6, 1.75, 7.0, [
    ['Caso ilustrativo', 'Persona · situação', 'Decisão', 'Oferta / ação'],
    ['1 · Fictício', 'Esporádicos ao ar livre · mensal, renovação ligada', 'Contatar', 'WhatsApp · desafio ao ar livre'],
    ['2 · Fictício', 'Treino em ambiente fechado · mensal, renovação ligada', 'Contatar', 'Push e e-mail · desafio em casa ou na academia'],
    ['3 · Fictício', 'Frequentes ao ar livre · renovação desligada', 'Não contatar', 'Excluir da campanha, mesmo com score elevado'],
], [1.2, 2.25, 1.0, 2.55], tam=11, alturas=[0.42, 0.8, 0.8, 0.8])
texto(s, 0.6, 4.65, 7.0, 0.5, 'Demonstração da mensagem', tam=14, cor=ESCURO, negrito=True)
texto(s, 0.6, 5.15, 7.0, 1.3, 'A captura ao lado mostra a interface com uma pessoa sintética (código A-012), persona Sem treino, plano mensal e oferta de recomeço. Os dados e o texto são demonstrativos; não representam um assinante real nem autorizam contato.', tam=12, cor=CINZA)
s.shapes.add_picture(str(TELA), Inches(7.9), Inches(1.75), width=Inches(4.83))
texto(s, 7.9, 5.25, 4.83, 1.6, 'Tela do app com dados sintéticos. O aplicativo prepara a mensagem e exige revisão humana; não envia mensagens.', tam=11, cor=CINZA)

s = novo('A3 · DIÁRIO DE DECISÕES', 'Sete decisões que definem o plano; a da API mudou depois da orientação do professor',
         'docs/relatorios/Diario_Decisoes.md (alternativas, evidência e quem decidiu em cada entrada); decisoes.md para as decisões de limpeza.', 'A3')
tabela(s, 0.6, 1.75, 12.13, [
    ['Data', 'Decisão', 'Escolha', 'Alternativa descartada', 'Evidência'],
    ['16/12', 'O que o modelo prevê', 'Saída em 60 dias, todos os pagantes', 'Saída no mês; desligamento da renovação', 'Ciclo do mensal; AUC 0,926'],
    ['16/12', 'Cobrança recusada no simulador', 'Fora do simulador', 'Manter; retreinar', 'Peso com sinal trocado (19,6% × 10,7%)'],
    ['16–17/12', 'Uso da API de IA', 'Mensagens salvas no app', 'Chamar a API a cada mensagem', 'Orientação do professor de Tecnologia'],
    ['17/12', 'D1 · Quando agir', 'Antes, pelo score (B)', 'No cancelamento (A)', 'A alcança 30% das saídas'],
    ['17/12', 'D2 · Renovação desligada', 'Não contatar', 'Ligação do CS', '28,6% saem com ou sem mensagem'],
    ['17/12', 'D3 · Frequentes ao ar livre', 'Só os mensais', 'Não contatar ninguém', 'Desafio funcionou no mensal'],
    ['17/12', 'D4 · Oferta', 'Um desafio por perfil', 'Mesmo desafio para todos', 'Rubrica penaliza oferta única'],
], [1.0, 2.6, 2.75, 2.9, 2.88], tam=11, alturas=0.5)

s = novo('A4 · REGISTRO DE USO DE IA', 'A IA propôs; o grupo manteve, mudou ou descartou, e registrou o motivo',
         'PRs 11, 12 e 13 (descrições, revisões e commits com "Co-Authored-By: Claude"); docs/relatorios/Diario_Decisoes.md.', 'A4')
tabela(s, 0.6, 1.75, 12.13, [
    ['Ferramenta · uso', 'O que a IA propôs', 'O que o grupo fez', 'Motivo'],
    ['Claude Code (Opus 5.5) · modelo e regra de contato', 'Corte pela capacidade do CRM: 1.500 WhatsApp e 300 CS', 'Manteve; PR 11 aprovado na revisão', 'Os tetos do case limitam o alcance, não o score'],
    ['Claude Code · amostra pública do app', 'Assinantes reais, sem ID e com valores arredondados', 'Descartou: trocou por dados sintéticos', 'Revisão do PR 12 achou linhas únicas na amostra'],
    ['Claude Code · mensagens', 'Gerar pela API do Claude Haiku 5.5', 'Mudou: mensagens escritas no Claude Code e salvas no app', 'O professor dispensou a API; o prompt é o mesmo'],
    ['Claude Code · simulador', 'Tirar a cobrança recusada, com peso de sinal trocado', 'Manteve, sem retreinar o modelo', 'Só 238 casos no treino'],
    ['Claude Code · decisões D1 a D4', 'Desafio de recomeço para Sem treino', 'Manteve (17/12)', 'Desafio longo é demais para quem está parado'],
    ['Claude Code · ROI e deck', 'Corte de referência de 50% para comparar com o adotado', 'Manteve no slide 4; revisa os números', 'Sem registro da frase de 24/11, a comparação usa dados do teste'],
], [3.0, 3.2, 3.1, 2.83], tam=11, alturas=[0.42, 0.68, 0.68, 0.68, 0.6, 0.6, 0.68])


# ------------------------------------------------------------------ notas: onde está cada número
ONDE = {
    1: 'Churn de 6,6% e 5,6%, saídas de jun. a set. e base de 14.753: src/validacao/recalculo_valores.py -> saidas/validacao/validacao.md. 970 = 6,6% x 14.753; R$ 115 mil = 970 x R$ 118 de CAC (enunciado, seção 03). 70% pela loja: enunciado, seção 01.',
    2: 'Assinantes, score médio, risco alto e contatos: src/modelo/pontuar.py -> saidas/modelo/score_por_persona.csv. Saída e receita de setembro: src/personas/personas_3_4.py -> saidas/personas/ e Personas_3_4.md. 3,5 pp e 28,6%: Uplift_Campanha_Agosto.md.',
    3: 'Saídas pela loja e pelo site: validacao.md. 193 saídas evitadas, R$ 17,2 mil e ROI: src/roi/planilha.py -> saidas/roi/Vitaliza_ROI.xlsx, aba Cenários. Precisão e AUC: Modelo_Preditivo.md.',
    4: 'Precisão e recall por corte: src/modelo/treinar.py -> saidas/modelo/precisao_recall_por_corte.csv. Corte de 50% e 578 dos 600: score_teste.parquet com base_teste.parquet (dados/processados/modelo). Regra de contato: src/modelo/regra_contato.json.',
    5: 'Todos os números: saidas/roi/Vitaliza_ROI.xlsx (aba Cenários; premissas com fonte na aba Premissas). Público por canal: saidas/modelo/plano_contato.csv.',
    6: 'Cenário pessimista: Vitaliza_ROI.xlsx. 5.577 anuais fora da janela: score_3009.parquet, situação "anual, renova depois de 60 dias". +3,5 pp de desligamento com cupom: Uplift_Campanha_Agosto.md. Score de 16,4% contra 11,1%: Modelo_Preditivo.md.',
}
for i, txt in ONDE.items():
    prs.slides[i].notes_slide.notes_text_frame.text = 'Onde está cada número. ' + txt

SAIDA.parent.mkdir(parents=True, exist_ok=True)
prs.save(SAIDA)
print('Gerado:', SAIDA.relative_to(ROOT), '|', len(prs.slides), 'slides')
