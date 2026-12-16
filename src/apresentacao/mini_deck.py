"""LEGADO: mini deck da entrega de 15/11/2026, baseado no K-Means antigo K=5 e em churn.

Não regenerar nem usar na entrega final. Use src/apresentacao/mini_deck_perfil_assinantes.py.

Números lidos dos agregados publicados (saidas/dashboard/dados_agregados_para_html_final.json, saidas/etapa2/comparacao_k_2a8.csv,
 saidas/etapa3/churn_por_oportunidade_renovacao.csv) e gráficos de saidas/eda/.
Execução: python src/apresentacao/mini_deck.py  ->  saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx
"""
if __name__ == "__main__":
    raise SystemExit("Gerador histórico baseado em K=5. Use src/apresentacao/mini_deck_perfil_assinantes.py.")

from pathlib import Path
import json
import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
EDA = ROOT / 'saidas/eda'
OUT = ROOT / 'saidas/apresentacao/Vitaliza_Grupo8_mini_deck_EDA.pptx'
BASE = json.loads((ROOT / 'saidas/dashboard/dados_agregados_para_html_final.json').read_text(encoding='utf-8'))
SEG = {s['id']: s for s in BASE['segments']}
KS = pd.read_csv(ROOT / 'saidas/etapa2/comparacao_k_2a8.csv').to_dict('records')
REN = pd.read_csv(ROOT / 'saidas/etapa3/churn_por_oportunidade_renovacao.csv')
ANIV = pd.read_csv(ROOT / 'saidas/etapa3/aniversariantes_nov_dez_por_persona.csv')
# Personas do Customer Segmentation Report (frente de Negócios): C0 e C1 unidos em Ativos Estáveis.
PERSONA = {0: 'Ativos Estáveis', 1: 'Ativos Estáveis', 2: 'Ocasionais ao Ar Livre', 3: 'Anuais Desconectados', 4: 'Recém-chegados em Formação'}

INK, MUTED, TINT, WHITE = RGBColor(0x14, 0x2B, 0x2A), RGBColor(0x52, 0x51, 0x4E), RGBColor(0xEE, 0xF3, 0xF2), RGBColor(0xFF, 0xFF, 0xFF)
DARK, ON_DARK, ON_DARK_2 = RGBColor(0x12, 0x2E, 0x2C), RGBColor(0xF4, 0xF7, 0xF6), RGBColor(0xB9, 0xCC, 0xC8)
RISK = RGBColor(0xD0, 0x3B, 0x3B)
CLUSTER = {0: '2a78d6', 1: 'eb6834', 2: '1baf7a', 3: 'eda100', 4: 'e87ba4'}
HEAD, BODY = 'Cambria', 'Calibri'
W, H = Inches(13.333), Inches(7.5)
MX = Inches(0.6)


def pct(v, d=1):
    return f'{v:.{d}f}%'.replace('.', ',')


def num(v):
    return f'{v:,.0f}'.replace(',', '.')


def texto(slide, x, y, w, h, partes, tam=16, cor=INK, fonte=BODY, negrito=False, alinh=PP_ALIGN.LEFT, ancora=MSO_ANCHOR.TOP, nome=None):
    """partes: str ou lista de parágrafos; cada parágrafo é str ou lista de (texto, {opções})."""
    caixa = slide.shapes.add_textbox(x, y, w, h)
    if nome:
        caixa.name = nome
    tf = caixa.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ancora
    paragrafos = [partes] if isinstance(partes, str) else partes
    for i, par in enumerate(paragrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinh
        p.space_after = Pt(6)
        for trecho, op in ([(par, {})] if isinstance(par, str) else par):
            r = p.add_run()
            r.text = trecho
            f = r.font
            f.name = op.get('fonte', fonte)
            f.size = Pt(op.get('tam', tam))
            f.bold = op.get('negrito', negrito)
            f.color.rgb = op.get('cor', cor)
    return caixa


def fundo(slide, cor):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = cor


def titulo(slide, t, sub=None):
    texto(slide, MX, Inches(0.45), Inches(12.1), Inches(0.8), t, tam=30, fonte=HEAD, negrito=True, nome='Título')
    if sub:
        texto(slide, MX, Inches(1.2), Inches(12.1), Inches(0.45), sub, tam=14, cor=MUTED, nome='Subtítulo')


def rodape(slide, n, escuro=False):
    cor = ON_DARK_2 if escuro else MUTED
    texto(slide, MX, Inches(7.0), Inches(9), Inches(0.3), 'Vitaliza · Grupo 8 · EDA e segmentação · dados até 30/09/2026', tam=10, cor=cor, nome='Rodapé')
    texto(slide, Inches(11.9), Inches(7.0), Inches(0.83), Inches(0.3), str(n), tam=10, cor=cor, alinh=PP_ALIGN.RIGHT, nome='Número')


def cartao(slide, x, y, w, h, cor=TINT, nome=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = cor
    s.line.fill.background()
    s.shadow.inherit = False
    if nome:
        s.name = nome
    return s


def bolinha(slide, x, y, d, hexcor, rotulo='', nome=None):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, d, d)
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor.from_string(hexcor)
    s.line.fill.background()
    s.shadow.inherit = False
    if nome:
        s.name = nome
    if rotulo:
        tf = s.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = rotulo
        r.font.size, r.font.bold, r.font.name = Pt(12), True, BODY
        r.font.color.rgb = WHITE
    return s


def imagem(slide, nome, x, y, w=None, h=None, alt=''):
    pic = slide.shapes.add_picture(str(EDA / nome), x, y, w, h)
    pic.name = nome
    pic._element.nvPicPr.cNvPr.set('descr', alt)
    return pic


def eixo(ch, cor=MUTED):
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.name = BODY
        ax.tick_labels.font.color.rgb = cor
        ax.format.line.color.rgb = RGBColor(0xD5, 0xD9, 0xD8)
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xE4, 0xE3, 0xDF)
    ch.category_axis.has_major_gridlines = False


def marcador(p):
    """Marcador de lista nativo do PowerPoint, com recuo pendurado."""
    pPr = p._p.get_or_add_pPr()
    pPr.set('marL', str(Inches(0.28)))
    pPr.set('indent', str(-Inches(0.28)))
    bu = pPr.makeelement(qn('a:buChar'), {'char': '•'})
    pPr.append(bu)
    p.space_after = Pt(10)


def notas(slide, t):
    slide.notes_slide.notes_text_frame.text = t


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    branco = prs.slide_layouts[6]
    base_n, churn_n = BASE['base_n'], BASE['churn_n']
    base_pct = churn_n / base_n * 100
    c3 = SEG[3]
    ren = {int(r['cluster_id']): r for r in REN[REN.exposicao_renovacao == 'anual_aniversario_setembro'].to_dict('records')}

    # 1 · Capa
    s = prs.slides.add_slide(branco)
    fundo(s, DARK)
    texto(s, MX, Inches(1.6), Inches(11), Inches(0.4), 'VITALIZA · GRUPO 8 · ENTREGA DE 15/11/2026', tam=13, cor=ON_DARK_2, negrito=True)
    texto(s, MX, Inches(2.2), Inches(11.5), Inches(2.0), 'Quem sai da Vitaliza e onde a retenção pode agir', tam=44, cor=ON_DARK, fonte=HEAD, negrito=True)
    texto(s, MX, Inches(4.25), Inches(11), Inches(0.9),
          'Análise exploratória e segmentação K-Means · coorte de pagantes em 01/09/2026 · saída observada em setembro', tam=18, cor=ON_DARK_2)
    for k in range(5):
        bolinha(s, MX + Inches(0.55) * k, Inches(5.55), Inches(0.36), CLUSTER[k], nome=f'Motivo C{k}')
    texto(s, MX + Inches(3.0), Inches(5.55), Inches(8.5), Inches(0.4), 'Gabriel · Gabriela · Rodolfo · Tarsila · Thiago', tam=14, cor=ON_DARK, ancora=MSO_ANCHOR.MIDDLE)
    notas(s, 'Mini deck da trilha de Tecnologia: o que a análise exploratória mostrou e como chegamos aos cinco segmentos. Os números vêm do HTML final e dos scripts no repositório.')

    # 2 · Resumo executivo
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'O risco se concentra em quem parou de usar o app', 'Resumo executivo')
    stats = [(num(base_n), 'assinantes pagantes na coorte de 01/09/2026'),
             (pct(base_pct, 2), f'saíram em setembro ({num(churn_n)} encerramentos)'),
             (pct(c3['churn_n'] / churn_n * 100, 0), f"das saídas vêm do C3 · Pouco ativos, que é {pct(c3['n'] / base_n * 100)} da base")]
    for i, (v, lab) in enumerate(stats):
        x = MX + Inches(4.1) * i
        cartao(s, x, Inches(1.95), Inches(3.8), Inches(1.75), nome=f'Número {i + 1}')
        texto(s, x + Inches(0.3), Inches(2.1), Inches(3.3), Inches(0.9), v, tam=44, fonte=HEAD, negrito=True, cor=RISK if i == 2 else INK)
        texto(s, x + Inches(0.3), Inches(3.0), Inches(3.3), Inches(0.65), lab, tam=13, cor=MUTED)
    achados = [('1', 'A atividade é o sinal mais forte.', ' Quem saiu fez 3 treinos em julho e agosto; quem ficou, 8 (mediana).'),
               ('2', 'O tempo de casa, sozinho, não separa (AUC 0,51).', f" O momento da renovação, sim: entre anuais com aniversário em setembro, o C3 encerrou {pct(ren[3]['churn_pct'])}."),
               ('3', 'Cinco perfis estáveis orientam ações diferentes.', ' As ações são hipóteses a testar com grupo de controle, não efeito provado.')]
    for i, (n, forte, resto) in enumerate(achados):
        y = Inches(4.15) + Inches(0.85) * i
        bolinha(s, MX, y, Inches(0.45), '142b2a', n, nome=f'Achado {n}')
        texto(s, MX + Inches(0.7), y + Inches(0.02), Inches(11.4), Inches(0.75), [[(forte, {'negrito': True}), (resto, {})]], tam=16)
    rodape(s, 2)
    notas(s, 'Três números e três achados. A concentração no C3 e a janela de renovação anual são a mensagem principal para Negócios.')

    # 3 · Base e qualidade
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'Uma base auditada antes de qualquer conta', 'De 64.948 contas no app para 14.319 assinantes pagantes na coorte do modelo')
    funil = [('64.948', 'contas no aplicativo'), ('32.643', 'assinaturas históricas'), ('14.753', 'pagantes em 30/09/2026'), ('14.319', 'coorte de 01/09/2026')]
    for i, (v, lab) in enumerate(funil):
        y = Inches(1.95) + Inches(1.15) * i
        w = Inches(5.6) - Inches(0.55) * i
        cartao(s, MX, y, w, Inches(0.95), cor=TINT if i < 3 else RGBColor(0xD9, 0xEC, 0xE8), nome=f'Funil {i + 1}')
        texto(s, MX + Inches(0.3), y, Inches(1.9), Inches(0.95), v, tam=24, fonte=HEAD, negrito=True, ancora=MSO_ANCHOR.MIDDLE)
        texto(s, MX + Inches(2.2), y, w - Inches(2.3), Inches(0.95), lab, tam=14, cor=MUTED, ancora=MSO_ANCHOR.MIDDLE)
    linhas = [('Dimensão', 'O que achamos', 'O que fizemos'),
              ('Completude', '5.467 objetivos de onboarding vazios', 'Mantido como ausência'),
              ('Validade', '3.649 treinos com duração zero; 951 acima de 200 km', 'Marcados e fora das métricas afetadas'),
              ('Consistência', 'Tipos em português e inglês; fusos UTC e Brasília', 'Tipo e fuso padronizados'),
              ('Unicidade', '9.383 treinos que chegam pelo app e pelo relógio', 'Segunda cópia não conta'),
              ('Temporalidade', 'Mês sem uso: linha ausente (2025) ou zero (2026)', 'Ausência vira zero, com indicador')]
    tb = s.shapes.add_table(len(linhas), 3, Inches(6.75), Inches(1.95), Inches(6.0), Inches(4.4)).table
    tb.columns[0].width, tb.columns[1].width, tb.columns[2].width = Inches(1.55), Inches(2.6), Inches(1.85)
    for i, row in enumerate(linhas):
        for j, val in enumerate(row):
            c = tb.cell(i, j)
            c.text = val
            c.fill.solid()
            c.fill.fore_color.rgb = DARK if i == 0 else (TINT if i % 2 == 0 else WHITE)
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size, r.font.name = Pt(12), BODY
                    r.font.bold = i == 0 or j == 0
                    r.font.color.rgb = ON_DARK if i == 0 else INK
    rodape(s, 3)
    notas(s, 'As cinco dimensões de qualidade da aula 2. Os dados brutos nunca foram alterados; cada decisão está no decisoes.md.')

    # 4 · Saiu x ficou
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'Quem saiu já treinava menos em julho e agosto', 'Medianas de quem ficou (cinza) e de quem saiu (vermelho) em setembro; sem pontos extremos')
    imagem(s, '02_boxplot_saiu_ficou.png', Inches(1.05), Inches(1.75), h=Inches(5.05), alt='Boxplots das sete variáveis, quem ficou contra quem saiu')
    rodape(s, 4)
    notas(s, 'Treinos, dias ativos, sessões e treinos válidos: a mediana de quem saiu é metade ou menos. Tempo de assinatura é maior entre quem saiu, efeito do ciclo anual.')

    # 5 · Separação e faixas
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'A atividade separa quem sai; o tempo de casa, sozinho, não', 'AUC univariada: quanto cada variável, sozinha, separa quem saiu de quem ficou')
    imagem(s, '05_separacao_auc.png', MX, Inches(1.85), w=Inches(7.9), alt='AUC univariada por variável')
    cartao(s, Inches(8.85), Inches(1.95), Inches(3.9), Inches(3.55), nome='Leitura')
    texto(s, Inches(9.15), Inches(2.15), Inches(3.35), Inches(3.25), [
        [('Até 2 treinos em 2 meses', {'negrito': True})],
        [('10,3%', {'tam': 30, 'negrito': True, 'cor': RISK, 'fonte': HEAD}), (' de churn', {})],
        [('21 treinos ou mais', {'negrito': True})],
        [('2,5%', {'tam': 30, 'negrito': True, 'fonte': HEAD}), (' de churn', {})],
        [('Base: ' + pct(base_pct, 2) + '. Quem teve queda forte de agosto contra julho saiu 10,2%.', {'tam': 13, 'cor': MUTED})]], tam=15)
    rodape(s, 5)
    notas(s, 'Detalhe por faixa em saidas/eda/03_churn_por_faixa.png. Nenhuma variável sozinha passa de 0,67 de AUC: separar bem pede combinar sinais, o que fica para o modelo preditivo de 20/12.')

    # 6 · Correlação
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'Três medidas de atividade dizem quase a mesma coisa', 'Correlação de Spearman entre as sete variáveis do modelo e a saída em setembro')
    imagem(s, '04_correlacao_spearman.png', MX, Inches(1.75), h=Inches(5.1), alt='Matriz de correlação de Spearman')
    cartao(s, Inches(7.1), Inches(1.95), Inches(5.65), Inches(3.95), nome='Leitura')
    texto(s, Inches(7.4), Inches(2.15), Inches(5.1), Inches(4.3), [
        [('0,99', {'tam': 34, 'negrito': True, 'fonte': HEAD}), ('  entre treinos registrados, dias ativos e sessões no app', {})],
        [('Na distância do K-Means, a frequência pesa cerca de três vezes. Os grupos aprovados se mantêm; registramos isso como limite e vamos testar uma versão com uma só medida.', {'cor': MUTED, 'tam': 14})],
        [('−0,13', {'tam': 34, 'negrito': True, 'fonte': HEAD}), ('  é a correlação mais forte com a saída (treinos válidos)', {})],
        [('Correlação fraca com um evento raro (5%) é esperada. Ela aponta suspeitos, não prova causa.', {'cor': MUTED, 'tam': 14})]], tam=15)
    rodape(s, 6)
    notas(s, 'Decisão registrada no decisoes.md em 11/11/2026.')

    # 7 · Escolha do K
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'Cinco grupos: o K que equilibra as quatro lentes', 'K de 2 a 8 com as sete variáveis padronizadas (log1p, teto no p99,5, z-score), semente 42')
    cd = CategoryChartData()
    cd.categories = [f"K={k['k']}" for k in KS]
    cd.add_series('Silhueta (amostra de 1.800)', [round(k['silhueta_amostra_1800'], 3) for k in KS])
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, MX, Inches(1.85), Inches(7.2), Inches(4.7), cd)
    gf.name = 'Silhueta por K'
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = 'Silhueta por número de grupos'
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = INK
    eixo(ch)
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale, ch.value_axis.major_unit = 0.25, 0.40, 0.05
    ch.value_axis.tick_labels.number_format, ch.value_axis.tick_labels.number_format_is_linked = '0.00', False
    serie = ch.plots[0].series[0]
    serie.format.line.color.rgb = RGBColor(0x2A, 0x78, 0xD6)
    serie.format.line.width = Pt(2.25)
    serie.marker.size = 9
    serie.marker.format.fill.solid()
    serie.marker.format.fill.fore_color.rgb = RGBColor(0x2A, 0x78, 0xD6)
    escolhido = serie.points[[k['k'] for k in KS].index(5)].marker
    escolhido.size = 14
    escolhido.format.fill.solid()
    escolhido.format.fill.fore_color.rgb = INK
    pl = ch.plots[0]
    pl.has_data_labels = True
    pl.data_labels.number_format, pl.data_labels.number_format_is_linked = '0.000', False
    pl.data_labels.position = XL_LABEL_POSITION.ABOVE
    pl.data_labels.font.size, pl.data_labels.font.color.rgb = Pt(11), MUTED
    k5 = next(k for k in KS if k['k'] == 5)
    lentes = [('Inércia', 'A queda perde força depois de K=5'),
              ('Silhueta', f"{k5['silhueta_amostra_1800']:.3f}".replace('.', ',') + ' em K=5, a maior depois de K=2'),
              ('Estabilidade', f"ARI {k5['estabilidade_ari_3_sementes']:.3f}".replace('.', ',') + ' entre sementes; cai a 0,93 em K=8'),
              ('Negócio', 'Menor grupo com 9,2%; separa novos, parados, modalidade e frequentes')]
    for i, (k, v) in enumerate(lentes):
        y = Inches(1.95) + Inches(1.15) * i
        cartao(s, Inches(8.2), y, Inches(4.55), Inches(0.98), nome=f'Lente {k}')
        texto(s, Inches(8.45), y + Inches(0.1), Inches(4.1), Inches(0.35), k, tam=15, negrito=True)
        texto(s, Inches(8.45), y + Inches(0.45), Inches(4.1), Inches(0.5), v, tam=13, cor=MUTED)
    rodape(s, 7)
    notas(s, 'K=2 tem a maior silhueta (0,361), mas só separa uso alto de uso baixo. K=5 foi escolhido pelas quatro lentes da aula 3; nenhuma decide sozinha.')

    # 8 · Os cinco perfis
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'Cinco perfis de uso, quatro personas de Negócios', 'Medianas de julho e agosto; tamanho e churn de setembro; persona do Customer Segmentation Report')
    imagem(s, '06_boxplot_clusters.png', Inches(0.85), Inches(1.7), h=Inches(3.4), alt='Boxplots das variáveis por cluster')
    frases = {0: '6 treinos, quase nada ao ar livre', 1: '22 treinos e 29 sessões', 2: '4 treinos, todos ao ar livre',
              3: '0 treinos; 95% no plano anual', 4: '19 dias de casa, uso subindo'}
    for k in range(5):
        x = MX + Inches(2.45) * k
        y = Inches(5.25)
        cartao(s, x, y, Inches(2.3), Inches(1.6), nome=f'Perfil C{k}')
        bolinha(s, x + Inches(0.15), y + Inches(0.15), Inches(0.32), CLUSTER[k], nome=f'Cor C{k}')
        texto(s, x + Inches(0.55), y + Inches(0.12), Inches(1.7), Inches(0.4), f"C{k} · {SEG[k]['nome']}", tam=11, negrito=True)
        texto(s, x + Inches(0.15), y + Inches(0.55), Inches(2.05), Inches(1.0),
              [[(f"{num(SEG[k]['n'])} · churn {pct(SEG[k]['churn_pct'])}", {'negrito': True, 'tam': 11})], [(frases[k], {'tam': 11, 'cor': MUTED})],
               [('→ ' + PERSONA[k], {'negrito': True, 'tam': 11, 'cor': INK})]], tam=11)
    rodape(s, 8)
    notas(s, 'C0 e C1 viram uma persona só (Ativos Estáveis) porque não diferem em risco depois do ajuste por plano, canal, tempo de casa, idade e janela de renovação (razão de chances 1,21; IC 0,91–1,60). Os demais clusters viram uma persona cada.')

    # 9 · Churn por cluster e renovação
    s = prs.slides.add_slide(branco)
    fundo(s, WHITE)
    titulo(s, 'O C3 concentra as saídas, sobretudo na renovação anual', 'Churn de setembro por cluster; a base inteira saiu ' + pct(base_pct, 2))
    ordem = sorted(SEG, key=lambda k: -SEG[k]['churn_pct'])
    cd = CategoryChartData()
    cd.categories = [f"C{k} · {SEG[k]['nome']}" for k in ordem]
    cd.add_series('Churn em setembro (%)', [round(SEG[k]['churn_pct'], 2) for k in ordem])
    gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, MX, Inches(1.85), Inches(7.4), Inches(4.7), cd)
    gf.name = 'Churn por cluster'
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    eixo(ch)
    ch.category_axis.reverse_order = True
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 14, 0
    ch.value_axis.tick_labels.number_format, ch.value_axis.tick_labels.number_format_is_linked = '0"%"', False
    pl = ch.plots[0]
    pl.gap_width = 60
    pl.has_data_labels = True
    pl.data_labels.number_format, pl.data_labels.number_format_is_linked = '0.0"%"', False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size, pl.data_labels.font.color.rgb = Pt(12), INK
    for i, k in enumerate(ordem):
        pt = pl.series[0].points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(CLUSTER[k])
    nov = ANIV[(ANIV.mes == 'novembro') & (ANIV.persona == 'Anuais Desconectados')].iloc[0]
    dez = ANIV[(ANIV.mes == 'dezembro') & (ANIV.persona == 'Anuais Desconectados')].iloc[0]
    cartao(s, Inches(8.4), Inches(1.95), Inches(4.35), Inches(3.75), nome='Renovação anual')
    texto(s, Inches(8.7), Inches(2.1), Inches(3.8), Inches(4.4), [
        [('Anuais com aniversário em setembro', {'negrito': True})],
        [(pct(ren[3]['churn_pct']), {'tam': 32, 'negrito': True, 'cor': RISK, 'fonte': HEAD}), (f"  no C3 ({num(ren[3]['n'])} assinantes)", {})],
        [(pct(ren[1]['churn_pct']), {'tam': 32, 'negrito': True, 'fonte': HEAD}), (f"  no C1 ({num(ren[1]['n'])} assinantes)", {})],
        [('Próximos aniversários do C3', {'negrito': True})],
        [(f"{num(nov.aniversariantes)} em novembro e {num(dez.aniversariantes)} em dezembro: cabem no CS (teto de 300/mês). "
          f"Em 01/10, {num(nov.renovacao_ja_desligada_em_0110)} dos de novembro já tinham desligado a renovação.", {'tam': 13, 'cor': MUTED})]], tam=15)
    rodape(s, 9)
    notas(s, 'Taxas observadas em um mês, com intervalo de Wilson no HTML. Não são probabilidades individuais. C4 tem só 3 anuais aniversariantes: não extrapolar. '
             'Aniversariantes de novembro e dezembro em saidas/etapa3/aniversariantes_nov_dez_por_persona.csv (quem já desligou a renovação está no intervalo entre os dois avisos da loja).')

    # 10 · Limites e próximos passos
    s = prs.slides.add_slide(branco)
    fundo(s, DARK)
    texto(s, MX, Inches(0.45), Inches(12.1), Inches(0.8), 'O que ainda não dá para afirmar, e o que vem a seguir', tam=30, cor=ON_DARK, fonte=HEAD, negrito=True)
    blocos = [('Limites', ['Um único mês de saída (setembro): falta testar em outras coortes.',
                           'Correlação e cruzamento apontam suspeitos; não provam causa.',
                           'Três variáveis de frequência quase iguais pesam a mais no K-Means.',
                           'A campanha de agosto por cluster é descritiva, não efeito causal.']),
              ('Próximos passos', ['Negócios: personas e plano de intervenção sobre os cinco perfis.',
                                   'Tecnologia: modelo preditivo de saída em 60 dias (20/12).',
                                   'Testar ações com grupo de controle antes de escalar.',
                                   'Reavaliar o K-Means com uma só medida de frequência.'])]
    for i, (t, itens) in enumerate(blocos):
        x = MX + Inches(6.2) * i
        cartao(s, x, Inches(1.6), Inches(5.9), Inches(4.0), cor=RGBColor(0x1C, 0x3F, 0x3C), nome=t)
        texto(s, x + Inches(0.35), Inches(1.85), Inches(5.3), Inches(0.5), t, tam=20, negrito=True, cor=ON_DARK)
        lista = texto(s, x + Inches(0.35), Inches(2.55), Inches(5.3), Inches(3.8), itens, tam=16, cor=ON_DARK_2)
        for p in lista.text_frame.paragraphs:
            marcador(p)
    rodape(s, 10, escuro=True)
    notas(s, 'Código, decisões e gráficos estão no repositório: src/etapa2, src/eda, saidas/eda e decisoes.md.')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print('salvo', OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
