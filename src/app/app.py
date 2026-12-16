# /// script
# [tool.marimo.display]
# theme = "system"
# ///
"""T6 · App de retenção da Vitaliza. Executar da raiz: python -m marimo run src/app/app.py"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Vitaliza · Retenção de assinantes")


@app.cell(hide_code=True)
def _():
    import html
    import json
    import sys
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mensagem as M
    import nucleo as N

    return M, N, html, json, mo, pd


@app.cell(hide_code=True)
def _(mo):
    mo.Html("""<style>
    .vt{--ink:#191919;--ink2:#666;--linha:#e3e3e3;--barra:#2a78d6;--trilho:#dbe8f8}
    .dark .vt{--ink:#efefef;--ink2:#9c9c9c;--linha:#3a3a3a;--barra:#5a9bea;--trilho:#26384d}
    .vt{color:var(--ink);line-height:1.5}
    .vt .cartoes{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:16px}
    .vt .cartao{border:1px solid var(--linha);border-radius:10px;padding:16px 18px}
    .vt .rot{color:var(--ink2);font-size:.85rem;margin:0 0 4px}
    .vt .num{font-size:2.5rem;font-weight:650;line-height:1.1}
    .vt .dec{font-size:1.35rem;font-weight:650;line-height:1.25;margin-bottom:6px}
    .vt .nota{color:var(--ink2);font-size:.875rem;margin-top:8px}
    .vt ul{margin:4px 0 0;padding-left:18px;list-style:disc}
    .vt .rolagem{overflow-x:auto}
    .vt table{border-collapse:collapse;width:100%}
    .vt th,.vt td{text-align:left;padding:8px 12px 8px 0;border-bottom:1px solid var(--linha);font-weight:400}
    .vt th{color:var(--ink2);font-size:.85rem}
    .vt .n{text-align:right;font-variant-numeric:tabular-nums}
    .vt .medidor{position:relative;height:10px;border-radius:5px;background:var(--trilho);margin:14px 0 22px}
    .vt .medidor i{position:absolute;inset:0 auto 0 0;border-radius:5px;background:var(--barra)}
    .vt .medidor b{position:absolute;top:-3px;height:16px;width:2px;background:var(--ink2)}
    .vt .medidor span{position:absolute;top:15px;font-size:.75rem;color:var(--ink2);transform:translateX(-50%)}
    .vt .faixa{display:inline-block;margin-left:10px;font-size:1rem;font-weight:600;vertical-align:middle}
    .vt .faixa em{font-style:normal;margin-right:5px}
    </style>""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Quem contatar, por quê e com qual mensagem

    Escolha um assinante. O app calcula a chance de a pessoa sair em 60 dias, mostra a decisão de contato e prepara a mensagem.
    Os dados são uma amostra de 30/09/2026, sem identificação e com valores arredondados.
    """)
    return


@app.cell(hide_code=True)
def _(N):
    amostra = N.carregar_amostra()
    prontas = N.mensagens_prontas()
    return amostra, prontas


@app.cell(hide_code=True)
def _(amostra, mo):
    f_decisao = mo.ui.dropdown(["todas"] + sorted(amostra.decisao.unique()), value="contatar", label="Decisão", allow_select_none=False)
    f_faixa = mo.ui.dropdown(["todos", "alto", "médio", "baixo"], value="todos", label="Risco", allow_select_none=False)
    return f_decisao, f_faixa


@app.cell(hide_code=True)
def _(amostra, f_decisao, f_faixa, mo):
    _x = amostra[(f_decisao.value == "todas") | amostra.decisao.eq(f_decisao.value)]
    _x = _x[(f_faixa.value == "todos") | _x.faixa.eq(f_faixa.value)].sort_values("score", ascending=False)
    _op = {f"{l.codigo} · {l.plano} · risco {l.faixa}": l.codigo for l in _x.itertuples()}
    pessoa = mo.ui.dropdown(_op, value=next(iter(_op), None), label="Assinante", searchable=True, allow_select_none=not _op)
    mo.hstack([f_decisao, f_faixa, pessoa], justify="start", gap=1.5, wrap=True)
    return (pessoa,)


@app.cell(hide_code=True)
def _(amostra, mo, pessoa):
    mo.stop(pessoa.value is None, mo.callout("Nenhum assinante da amostra atende aos dois filtros. Mude a decisão ou o risco.", kind="neutral"))
    original = amostra[amostra.codigo.eq(pessoa.value)].iloc[0].to_dict()
    s_treinos = mo.ui.slider(0, 30, value=int(original["treinos_30d"]), label="Treinos nos últimos 30 dias", show_value=True)
    s_app = mo.ui.slider(0, 60, value=min(60, int(original["sessoes_app_mes"])), label="Aberturas do app no mês", show_value=True)
    s_renova = mo.ui.switch(value=bool(original["renovacao_desligada"]), label="Desligou a renovação automática")
    s_recusa = mo.ui.switch(value=bool(original["recusas_90d"]), label="Teve cobrança recusada em 90 dias")
    return original, s_app, s_recusa, s_renova, s_treinos


@app.cell(hide_code=True)
def _(N, original, s_app, s_recusa, s_renova, s_treinos):
    _mudou = (s_treinos.value != int(original["treinos_30d"]) or s_app.value != min(60, int(original["sessoes_app_mes"]))
              or s_renova.value != bool(original["renovacao_desligada"]) or s_recusa.value != bool(original["recusas_90d"]))
    simulado = _mudou
    atual = N.simular(original, s_treinos.value, s_app.value, s_renova.value, s_recusa.value) if _mudou else original
    return atual, simulado


@app.cell(hide_code=True)
def _(N, atual, html, mo, original, simulado):
    def _pct(v):
        return "menos de 1%" if v < 0.01 else "mais de 99%" if v > 0.99 else f"{100 * v:.0f}%"

    _icone = {"alto": ("▲", "#dc3c3d"), "médio": ("◆", "#d98a00"), "baixo": ("●", "#0a9a20")}[atual["faixa"]]
    _t = N.taxa_observada(atual)
    _obs = (f"No teste com dados reais, {100 * _t[0]:.0f} de cada 100 pessoas nesta mesma situação e faixa saíram."
            if _t else "Há poucas pessoas nesta situação e faixa no teste para comparar.")
    if _t and atual["score"] > 1.5 * _t[0]:
        _obs += " O modelo exagera o risco aqui: use o número para decidir quem vem primeiro, não para prever quantos saem."
    _antes = f"<div class='nota'>Simulação: antes era {_pct(original['score'])}.</div>" if simulado else ""
    _canal = f"{atual['canal_contato']} · {atual['oferta']}" if atual["canal_contato"] else "Sem mensagem"
    _motivos = "".join(f"<li>{html.escape(m)}</li>" for m in atual["motivos"].split(" · "))
    mo.Html(f"""<div class="vt"><div class="cartoes">
      <div class="cartao"><p class="rot">Chance de sair em 60 dias</p>
        <div><span class="num">{_pct(atual['score'])}</span><span class="faixa"><em style="color:{_icone[1]}">{_icone[0]}</em>risco {atual['faixa']}</span></div>
        <div class="medidor" role="img" aria-label="Chance de sair: {_pct(atual['score'])}"><i style="width:{max(1, 100 * atual['score']):.1f}%"></i>
          <b style="left:10%"></b><span style="left:10%">10%</span><b style="left:20%"></b><span style="left:20%">20%</span></div>
        <div class="nota">{_obs}</div>{_antes}</div>
      <div class="cartao"><p class="rot">O que mais pesa no risco</p><ul>{_motivos}</ul>
        <div class="nota">{html.escape(atual['situacao'].capitalize())}. Persona: {html.escape(atual['persona'])}.</div></div>
      <div class="cartao"><p class="rot">Decisão</p><div class="dec">{html.escape(atual['decisao'].capitalize())}</div>
        <div>{html.escape(_canal)}</div><div class="nota">{html.escape(atual['porque'])}</div></div>
    </div></div>""")
    return


@app.cell(hide_code=True)
def _(mo, s_app, s_recusa, s_renova, s_treinos):
    mo.accordion({"E se o comportamento mudasse? Simule": mo.vstack([
        mo.hstack([s_treinos, s_app], justify="start", gap=2, wrap=True),
        mo.hstack([s_renova, s_recusa], justify="start", gap=2, wrap=True),
        mo.md("O modelo roda de novo a cada mudança. Ele mostra o que anda junto com a saída; não prova que fazer a pessoa treinar mais evita o cancelamento."),
    ])})
    return


@app.cell(hide_code=True)
def _(M, atual, mo):
    _com_contato = bool(atual["canal_contato"])
    gerar = mo.ui.run_button(label="Gerar mensagem com IA", kind="success", disabled=not (_com_contato and M.tem_chave()))
    _itens = [mo.md("## Mensagem")]
    if not _com_contato:
        _itens.append(mo.callout(f"{atual['porque']} Por isso, não há mensagem para esta pessoa.", kind="neutral"))
    else:
        _itens.append(gerar)
        if not M.tem_chave():
            _itens.append(mo.md("O botão precisa da chave da API no arquivo `.env`. Sem ela, o app mostra um texto pronto."))
    mo.vstack(_itens)
    return (gerar,)


@app.cell(hide_code=True)
def _(M, atual, gerar, mo, prontas, simulado):
    mo.stop(not atual["canal_contato"])
    _aviso = None
    if gerar.value:
        try:
            with mo.status.spinner("Escrevendo as duas variantes"):
                resultado = M.gerar(atual)
            origem = f"Gerada agora pela IA ({resultado['modelo']}). Custo: R$ {resultado['custo_rs']:.4f}.".replace("0.", "0,")
        except M.SemMensagem as _e:
            _aviso = mo.callout(f"Não foi possível gerar. {_e}", kind="danger")
            resultado, origem = M.texto_modelo(atual), "Texto fixo escrito pelo grupo, sem IA."
    elif atual["codigo"] in prontas and not simulado:
        resultado, origem = prontas[atual["codigo"]], "Gerada antes pela IA e salva para a demonstração."
    else:
        resultado, origem = M.texto_modelo(atual), "Texto fixo escrito pelo grupo, sem IA."
    _titulo = M.BRIEFING["3_canal"][atual["canal_contato"]]["titulo_max"] > 0
    campos = mo.ui.dictionary({
        f"{v}_{c}": (mo.ui.text if c == "titulo" else mo.ui.text_area)(value=resultado[v][c], full_width=True, label="Título" if c == "titulo" else "Texto")
        for v in ("variante_a", "variante_b") if v in resultado for c in (("titulo", "texto") if _titulo else ("texto",))})
    _aviso
    return campos, origem


@app.cell(hide_code=True)
def _(M, atual, campos, mo, origem):
    _canal = atual["canal_contato"]
    _rodape = M.BRIEFING["rodape"][_canal]

    def _bloco(v, nome):
        _val = M.Variante(titulo=campos.value.get(f"{v}_titulo", ""), texto=campos.value[f"{v}_texto"])
        _erros = M.validar(_val, _canal)
        _lim = M.BRIEFING["3_canal"][_canal]["texto_max"]
        _status = (mo.callout("Precisa de ajuste: " + "; ".join(_erros) + ".", kind="warn") if _erros
                   else mo.md(f"✓ Dentro das regras · {len(_val.texto)} de {_lim} caracteres"))
        _itens = [mo.md(f"**{nome}**")] + [campos[k] for k in (f"{v}_titulo", f"{v}_texto") if k in campos.value]
        return mo.vstack(_itens + [_status])

    _v = [(v, n) for v, n in (("variante_a", "Variante A"), ("variante_b", "Variante B")) if f"{v}_texto" in campos.value]
    _nomes = _v if len(_v) > 1 else [("variante_a", "Roteiro para o atendente" if _canal == "CS" else "Mensagem")]
    mo.vstack([mo.md(origem), mo.hstack([_bloco(*v) for v in _nomes], widths="equal", gap=2, wrap=True),
               mo.md((f"Acrescentado no fim de toda mensagem: *{_rodape}*  \n" if _rodape else "")
                     + "Revise e edite antes de usar. O app não envia nada.")])
    return


@app.cell(hide_code=True)
def _(M, atual, mo):
    mo.stop(not atual["canal_contato"])
    mo.accordion({"O que a IA recebe": mo.vstack([
        mo.md("Só o que está abaixo. Nome, e-mail, ID, idade e contagens exatas não são enviados."),
        mo.md(f"**Parte que muda a cada pessoa**\n\n```text\n{M.pedido(atual)}\n```"),
        mo.md(f"**Parte fixa**\n\n```text\n{M.instrucao()}\n```")])})
    return


@app.cell(hide_code=True)
def _(N, mo, pd):
    _p = pd.read_csv(N.ROOT / "saidas/modelo/plano_contato.csv").fillna("")
    _milhar = lambda v: f"{v:,.0f}".replace(",", ".")
    _num = lambda v: f'<td class="n">{v}</td>'
    _linhas = "".join(
        f"<tr><td>{l.decisao.capitalize()}</td><td>{l.canal_contato or '–'}</td><td>{l.oferta or '–'}</td>"
        + _num(_milhar(l.assinantes)) + _num(_milhar(l.saidas_esperadas_60d)) + _num(f"R$ {_milhar(l.custo_contato_rs)}") + "</tr>"
        for l in _p.itertuples())
    mo.vstack([
        mo.md("## Plano do mês, com a base inteira"),
        mo.md(f"São {_milhar(_p.assinantes.sum())} assinantes em 30/09/2026 e R$ {_milhar(_p.custo_contato_rs.sum())} em contatos, sem contar o custo das ofertas. "
              "A regra ainda é provisória e aguarda a validação de Negócios."),
        mo.Html(f"""<div class="vt rolagem"><table><thead><tr><th>Decisão</th><th>Canal</th><th>Oferta</th><th class="n">Assinantes</th>
          <th class="n">Saídas esperadas em 60 dias</th><th class="n">Custo do contato</th></tr></thead><tbody>{_linhas}</tbody></table></div>"""),
    ])
    return


if __name__ == "__main__":
    app.run()
