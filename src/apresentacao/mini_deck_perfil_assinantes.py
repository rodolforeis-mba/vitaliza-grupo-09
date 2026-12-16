"""Gera o mini deck executivo orientado ao perfil dos assinantes.

Fonte: agregados versionados em saidas/segmentacao/ e saidas/personas/.
Não lê dados individuais nem arquivos brutos.
Execução: python src/apresentacao/mini_deck_perfil_assinantes.py
"""
from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "saidas/apresentacao/Vitaliza_Grupo8_Resumo_Assinantes.pptx"
PERFIL = ROOT / "saidas/segmentacao/perfil_grupos.csv"
DESCRITORES = ROOT / "saidas/segmentacao/descritores_grupos.csv"
MOMENTO = ROOT / "saidas/personas/saida_por_momento.csv"
PERSONAS = ROOT / "saidas/personas/personas.csv"

INK = RGBColor(20, 43, 42)
MUTED = RGBColor(82, 81, 78)
PALE = RGBColor(238, 243, 242)
WHITE = RGBColor(255, 255, 255)
ACCENT = RGBColor(37, 125, 224)
HEAD = "Cambria"
BODY = "Calibri"


def add_text(slide, x, y, w, h, text, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0.03)
    frame.margin_top = frame.margin_bottom = Inches(0.02)
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = str(text)
    run.font.name = BODY
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return shape


def new_slide(prs, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_text(slide, 0.65, 0.45, 12.0, 0.65, title, 28, INK, True)
    if subtitle:
        add_text(slide, 0.68, 1.15, 12.0, 0.45, subtitle, 13, MUTED)
    add_text(slide, 0.65, 7.05, 11.8, 0.25,
             "Vitaliza · Grupo 8 · dados até 30/09/2026", 9, MUTED)
    return slide


def add_bullets(slide, items, x=0.9, y=1.9, width=11.4, font_size=18, gap=0.72):
    for i, item in enumerate(items):
        yy = y + i * gap
        add_text(slide, x, yy, 0.35, 0.45, "•", font_size + 3, ACCENT, True)
        add_text(slide, x + 0.42, yy, width - 0.42, 0.62, item, font_size, INK)


def add_table(slide, headers, rows, x=0.65, y=1.85, w=12.0, h=4.7, font_size=11):
    table = slide.shapes.add_table(len(rows) + 1, len(headers),
                                   Inches(x), Inches(y), Inches(w), Inches(h)).table
    for j, header in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = str(header)
        cell.fill.solid()
        cell.fill.fore_color.rgb = INK
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PALE if i % 2 else WHITE
    for i, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    run.font.name = BODY
                    run.font.size = Pt(font_size)
                    run.font.bold = (i == 0)
                    run.font.color.rgb = WHITE if i == 0 else INK
    return table


def main():
    for path in [PERFIL, DESCRITORES, MOMENTO, PERSONAS]:
        if not path.exists():
            raise FileNotFoundError(f"Agregado necessário ausente: {path.relative_to(ROOT)}")

    perfil = pd.read_csv(PERFIL)
    descr = pd.read_csv(DESCRITORES)
    momento = pd.read_csv(MOMENTO)
    personas = pd.read_csv(PERSONAS)

    ordem = ["Frequentes ao ar livre", "Treino em ambiente fechado",
             "Esporádicos ao ar livre", "Novos", "Sem treino"]
    perfil = perfil.set_index("grupo").loc[ordem].reset_index()
    personas = personas.set_index("grupo").loc[ordem].reset_index()

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    # 1. Capa: começa pela pergunta correta da etapa.
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = INK
    add_text(s, 0.8, 1.2, 11.8, 0.5, "VITALIZA · GRUPO 8", 14, WHITE, True)
    add_text(s, 0.8, 2.0, 11.8, 1.5, "Quem são os assinantes?", 42, WHITE, True)
    add_text(s, 0.85, 3.8, 11.4, 0.9,
             "Perfil, comportamento e cinco segmentos de uso. A retenção entra como leitura adicional.",
             19, WHITE)
    add_text(s, 0.85, 6.85, 11.4, 0.3, "Coorte de 14.319 pagantes em 01/09/2026 · corte 30/09/2026", 10, WHITE)

    # 2. Retrato da base.
    s = new_slide(prs, "A base antes de formar os grupos",
                  "14.319 assinantes pagantes em 01/09/2026; comportamento observado em julho e agosto")
    add_bullets(s, [
        "58,4% estavam no plano anual; cerca de 6 em cada 10 tinham entre 35 e 54 anos.",
        "Dois terços moravam no Sudeste; saúde (18,0%) e performance (14,7%) eram os objetivos mais citados.",
        "Idade, sexo, região e canal ajudam a descrever os assinantes, mas pouco diferenciam a frequência de treino.",
        "A atividade precisa incluir treinos sincronizados por relógio; o BI subconta Garmin e Apple Watch."
    ], font_size=17)

    # 3. Escolha metodológica.
    s = new_slide(prs, "Três medidas, sem contar a frequência várias vezes",
                  "Uma medida por dimensão: frequência, modalidade e tempo de assinatura")
    add_bullets(s, [
        "Treinos válidos em julho e agosto, transformados pela raiz quadrada.",
        "Parcela dos treinos ao ar livre, sem imputar zero para quem não treinou.",
        "Tempo de assinatura, transformado por logaritmo e padronizado.",
        "1.127 pessoas sem treino válido ficaram em grupo separado; o K-Means foi aplicado às outras 13.192."
    ], font_size=17)

    # 4. Perfis.
    s = new_slide(prs, "Cinco perfis de uso",
                  "Medianas por grupo; os quatro primeiros clusters vêm do K-Means")
    rows = []
    for _, r in perfil.iterrows():
        outdoor = "—" if pd.isna(r.fracao_ar_livre_mediana) else f"{r.fracao_ar_livre_mediana:.0%}"
        rows.append([r.grupo, f"{int(r.n):,}".replace(",", "."),
                     f"{r.treinos_mediana:.0f}", outdoor,
                     f"{r.tempo_dias_mediana:.0f} dias"])
    add_table(s, ["Perfil", "Assinantes", "Treinos (2 meses)", "Ao ar livre", "Tempo de casa"], rows, font_size=11)

    # 5. Significado e negócio.
    s = new_slide(prs, "O que cada perfil sugere para o negócio",
                  "Recomendações são hipóteses para produto, conteúdo e comunicação — não efeitos comprovados")
    add_bullets(s, [
        "Frequentes ao ar livre: recursos de rota e evolução; conteúdo de performance; comunicação de baixa frequência.",
        "Treino em ambiente fechado: experiências indoor; conteúdo de saúde e bem-estar; progresso com comunicação configurável.",
        "Esporádicos ao ar livre: desafios opt-in; planos curtos de corrida e pedal; mensagens contextuais.",
        "Novos: menos fricção no primeiro acesso; conteúdo progressivo; jornada de boas-vindas nos primeiros 30 dias.",
        "Sem treino: pesquisar barreiras; trilhas de retomada de baixa barreira; comunicação empática e opt-in."
    ], font_size=15, gap=0.88)

    # 6. Perfil e objetivos.
    s = new_slide(prs, "Os grupos diferem pelo comportamento, não pelo risco",
                  "O perfil deve orientar a experiência; plano e canal ficam como descritores")
    top_obj = descr[(descr.dimensao == "tema_objetivo") & (descr.categoria != "sem resposta útil")].copy()
    top_obj = top_obj.sort_values(["grupo", "pct"], ascending=[True, False]).drop_duplicates("grupo")
    obj_map = dict(zip(top_obj.grupo, top_obj.categoria))
    rows = []
    for _, r in perfil.iterrows():
        p = personas[personas.grupo.eq(r.grupo)].iloc[0]
        rows.append([r.grupo, f"{r.pct_base:.1f}%", f"{r.pct_anual:.1f}%",
                     obj_map.get(r.grupo, "—"), f"{p.pct_receita:.1f}%"])
    add_table(s, ["Perfil", "% da base", "% anual", "Objetivo mais citado", "% da receita estimada"], rows, font_size=10)

    # 7. Retenção em separado.
    s = new_slide(prs, "Retenção é uma leitura adicional — e depende do contrato",
                  "Não misturar saída mensal com não renovação anual no aniversário")
    mensais = momento[momento.situacao.eq("mensal")]
    anuais = momento[momento.situacao.eq("anual no aniversário")]
    fora = momento[momento.situacao.eq("anual fora do aniversário")]
    n_m, s_m = int(mensais.n.sum()), int(mensais.saidas.sum())
    n_a, s_a = int(anuais.n.sum()), int(anuais.saidas.sum())
    n_f, s_f = int(fora.n.sum()), int(fora.saidas.sum())
    add_bullets(s, [
        f"Mensal: {s_m/n_m:.1%} de saída no mês ({s_m:,}/{n_m:,}).",
        f"Anual no mês de aniversário: {s_a/n_a:.1%} de não renovação ({s_a:,}/{n_a:,}).",
        f"Anual fora do aniversário: {s_f/n_f:.1%} de saída ({s_f:,}/{n_f:,}); não é a mesma oportunidade de renovação.",
        "Os resultados são observacionais; não demonstram que pertencer a um perfil cause a saída."
    ], font_size=17)

    # 8. Limites.
    s = new_slide(prs, "O que os dados permitem — e o que ainda falta",
                  "Transparência sobre incerteza e próximos passos")
    add_bullets(s, [
        "Silhueta 0,337: separação limitada; os grupos são perfis operacionais, não tipos naturais rígidos.",
        "Cadastro e relógio são retratos de 01/10, não históricos; objetivos são autodeclarados.",
        "A coorte de 01/09 não inclui novos assinantes de setembro; eles precisam de categoria sem janela comparável na fotografia de 30/09.",
        "Produto, conteúdo, comunicação e contato do CS precisam ser testados com grupos de controle."
    ], font_size=16)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("salvo:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
