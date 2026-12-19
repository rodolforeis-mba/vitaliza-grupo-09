# /// script
# [tool.marimo.display]
# theme = "system"
# ///
"""T6 · App de retenção da Vitaliza. Executar da raiz: python -m marimo run src/app/app.py

Cada bloco da tela é montado numa célula própria; as duas últimas só os colocam no lugar. Cores em estilo.css.
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Vitaliza · Retenção", css_file="estilo.css")


@app.cell(hide_code=True)
def _():
    import html
    import sys
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mensagem as M
    import nucleo as N

    return M, N, html, mo, pd


@app.cell(hide_code=True)
def _():
    # Ícones no próprio código (Lucide, licença ISC), para o app não depender da internet
    _tracos = {
        "pulso": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
        "WhatsApp": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
        "push e e-mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
        "CS": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
        "parar": '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/>',
        "alto": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4M12 17h.01"/>',
        "médio": '<circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>',
        "baixo": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    }

    def icone(nome, tamanho=20):
        return (f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_tracos[nome]}</svg>')

    def pct(v):
        return "menos de 1%" if v < 0.01 else "mais de 99%" if v > 0.99 else f"{100 * v:.0f}%"

    def milhar(v):
        return f"{v:,.0f}".replace(",", ".")

    return icone, milhar, pct


@app.cell(hide_code=True)
def _(icone, mo):
    mo.Html(f"""<div class="vt vt-topo"><h1>{icone('pulso', 24)}Vitaliza · Retenção de assinantes</h1>
      <span class="apoio">Modelo de 30/09/2026 · demonstração com dados sintéticos</span></div>""")
    return


@app.cell(hide_code=True)
def _(mo):
    aba = mo.ui.tabs({"Assinantes": "", "Plano do mês": ""})
    aba
    return (aba,)


@app.cell(hide_code=True)
def _(N, mo):
    amostra = N.carregar_amostra().sort_values("score", ascending=False)
    prontas = N.mensagens_prontas()
    escolhida, escolher = mo.state(None)
    desfeitas, desfazer = mo.state(0)
    return amostra, desfazer, desfeitas, escolher, escolhida, prontas


@app.cell(hide_code=True)
def _(amostra, mo):
    _n = amostra.decisao.value_counts()
    _op = {f"{d[0].upper()}{d[1:]} ({_n[d]})": d for d in ["contatar", "contatar (piloto)", "controle (sem contato)", "não contatar"]}
    f_decisao = mo.ui.dropdown({**_op, f"Todas ({len(amostra)})": "todas"}, value=next(iter(_op)), label="Decisão", allow_select_none=False, full_width=True)
    f_faixa = mo.ui.dropdown({"Todos": "todos", "Alto": "alto", "Médio": "médio", "Baixo": "baixo"}, value="Todos", label="Risco", allow_select_none=False, full_width=True)
    return f_decisao, f_faixa


@app.cell(hide_code=True)
def _(amostra, f_decisao, f_faixa):
    _x = amostra[(f_decisao.value == "todas") | amostra.decisao.eq(f_decisao.value)]
    visiveis = _x[(f_faixa.value == "todos") | _x.faixa.eq(f_faixa.value)]
    return (visiveis,)


@app.cell(hide_code=True)
def _(escolher, mo, pct, visiveis):
    # O CSS da página não entra nos botões do Marimo; por isso o estilo vai no rótulo e as cores vêm de variáveis
    _estilo = """<style>button{height:auto!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important}
      button:hover .li{background:var(--vt-fundo2)} button:focus-visible{outline:2px solid var(--vt-destaque)!important;outline-offset:1px}
      .markdown{display:block!important;width:100%} .paragraph{display:block!important;width:100%;margin:0!important}
      .li{display:block;box-sizing:border-box;width:100%;text-align:left;padding:9px 12px;border-radius:8px;font-size:14px;font-weight:400;line-height:1.4}
      .li b{font-weight:600;color:inherit} .li .l1{display:flex;justify-content:space-between;gap:8px}
      .li .tr{display:block;height:5px;border-radius:3px;margin-top:6px;background:var(--vt-trilho);overflow:hidden}
      .li .tr span{display:block;height:100%;background:var(--vt-destaque)}</style>"""

    def _item(l):
        _v = f"--sel-{l.codigo}"
        _p = pct(l.score).replace("menos de ", "&lt;").replace("mais de ", "&gt;")
        return (f'{_estilo}<span class="li" style="background:var({_v});color:var({_v}-tinta, var(--vt-tinta))"><span class="l1"><span><b>{l.codigo}</b> · {l.plano}</span>'
                f'<b>{_p}</b></span><span class="tr"><span style="width:{max(1, 100 * l.score):.0f}%"></span></span></span>')

    botoes = mo.ui.array([
        mo.ui.button(label=_item(l), kind="neutral", full_width=True, on_click=lambda _, c=l.codigo: escolher(c),
                     tooltip=f"Ver {l.codigo}: {l.persona}, risco {l.faixa}") for l in visiveis.itertuples()])
    return (botoes,)


@app.cell(hide_code=True)
def _(amostra, escolhida, visiveis):
    _c = escolhida()
    codigo = _c if _c in set(visiveis.codigo) else (visiveis.codigo.iloc[0] if len(visiveis) else None)
    original = amostra[amostra.codigo.eq(codigo)].iloc[0].to_dict() if codigo else None
    return codigo, original


@app.cell(hide_code=True)
def _(desfeitas, mo, original):
    mo.stop(original is None)
    desfeitas()  # o botão Desfazer recria os controles com os valores da pessoa
    s_treinos = mo.ui.slider(0, 30, value=int(original["treinos_30d"]), label="Treinos nos últimos 30 dias", show_value=True)
    s_app = mo.ui.slider(0, 60, value=min(60, int(original["sessoes_app_mes"])), label="Aberturas do app no mês", show_value=True)
    s_renova = mo.ui.switch(value=bool(original["renovacao_desligada"]), label="Desligou a renovação automática")
    return s_app, s_renova, s_treinos


@app.cell(hide_code=True)
def _(N, original, s_app, s_renova, s_treinos):
    simulado = (s_treinos.value != int(original["treinos_30d"]) or s_app.value != min(60, int(original["sessoes_app_mes"]))
                or s_renova.value != bool(original["renovacao_desligada"]))
    atual = N.simular(original, s_treinos.value, s_app.value, s_renova.value) if simulado else original
    return atual, simulado


@app.cell(hide_code=True)
def _(atual, html, icone, mo, simulado):
    _canal, _controle = atual["canal_contato"], atual["grupo_teste"] == "controle"
    _acao = ({"WhatsApp": "Contatar por WhatsApp", "push e e-mail": "Contatar por push e e-mail", "CS": "Ligar: piloto do CS"}.get(_canal)
             or ("Não contatar: grupo de controle" if _controle else "Não contatar"))
    _oferta = f"<p>Oferta: {html.escape(atual['oferta'])}.</p>" if _canal else ""
    b_decisao = mo.Html(f"""<div class="vt vt-decisao {'agir' if _canal else ''}">{icone(_canal or 'parar', 26)}<div>
      <p class="acao">{_acao}{' (simulação)' if simulado else ''}</p>{_oferta}<p>{html.escape(atual['porque'])}</p></div></div>""")
    return (b_decisao,)


@app.cell(hide_code=True)
def _(N, atual, html, icone, mo, original, pct, simulado):
    _t = N.taxa_observada(atual)
    # Opção A da revisão de 17/12: o score ordena; o número principal é a saída observada de pessoas parecidas
    if _t:
        _titulo, _num = "Saída de pessoas parecidas em 60 dias", pct(_t[0])
        _obs = (f"No teste com dados reais, {100 * _t[0]:.0f} de cada 100 pessoas parecidas saíram. "
                f"Score do modelo: {pct(atual['score'])}, usado para ordenar quem contatar primeiro.")
    else:
        _titulo, _num = "Chance de sair em 60 dias (score do modelo)", pct(atual["score"])
        _obs = "Há poucas pessoas parecidas no teste para comparar; o score serve só para ordenar."
    _antes = f'<p class="forte">Antes da simulação: {pct(original["score"])}</p>' if simulado else ""
    _f = atual["faixa"]
    _motivos = "".join(f"<li>{html.escape(m)}</li>" for m in atual["motivos"].split(" · "))
    b_risco = mo.Html(f"""<div class="vt vt-dupla">
      <div class="vt-cartao"><p class="apoio">{_titulo}</p>
        <div class="vt-linha"><span class="vt-num">{_num}</span><span class="vt-nivel {_f.replace('é', 'e')}">{icone(_f, 18)}risco {_f}</span></div>
        <div class="vt-barra"><i style="width:{max(1, 100 * atual['score']):.1f}%"></i></div>{_antes}<p class="apoio">{_obs}</p></div>
      <div class="vt-cartao"><p class="apoio">O que mais pesa neste risco</p><ul class="vt-motivos">{_motivos}</ul>
        <p class="apoio">{html.escape(atual['persona'])} · {html.escape(atual['situacao'])}</p></div></div>""")
    return (b_risco,)


@app.cell(hide_code=True)
def _(codigo, mo, simulado):
    codigo, simulado  # outra pessoa ou outra simulação: o botão volta ao estado inicial
    gerar = mo.ui.run_button(label="""<style>.paragraph{display:block!important;width:100%;margin:0!important} button{height:auto!important;padding:9px 16px!important;border:0!important;border-radius:8px!important;background:var(--vt-destaque)!important;box-shadow:none!important}
      button:hover{filter:brightness(1.1)} button:focus-visible{outline:2px solid var(--vt-tinta)!important;outline-offset:2px}</style><span style="color:var(--vt-sobre-destaque);font-size:14px;font-weight:600">Gerar com IA</span>""")
    return (gerar,)


@app.cell(hide_code=True)
def _(M, atual, gerar, mo, prontas, simulado):
    aviso, resultado, origem = None, None, ""
    if atual["canal_contato"]:
        resultado, origem = M.texto_modelo(atual), "Texto fixo do grupo, sem IA"
        _salva = prontas.get(atual["codigo"], {})
        if _salva.get("prompt") == M.impressao(atual):  # vale só para os dados e o briefing com que foi escrita
            resultado, origem = _salva, "Gerada antes pela IA, sem chamada à API"
        elif simulado:
            origem = "Texto fixo do grupo: a mensagem salva não vale para a simulação"
        if gerar.value:
            try:
                with mo.status.spinner("Escrevendo as duas variantes"):
                    resultado = M.gerar(atual)
                origem = f"Gerada agora pela IA · R$ {resultado['custo_rs']:.4f}".replace(".", ",")
            except M.SemMensagem as _e:
                aviso = mo.callout(f"Não foi possível gerar. {_e}", kind="warn")
    _titulo = bool(resultado) and M.BRIEFING["3_canal"][atual["canal_contato"]]["titulo_max"] > 0
    campos = mo.ui.dictionary({
        f"{v}_{c}": (mo.ui.text if c == "titulo" else mo.ui.text_area)(
            value=resultado[v][c], full_width=True, debounce=400, label=f"{'Título' if c == 'titulo' else 'Texto'}{' da variante ' + v[-1].upper() if 'variante_b' in resultado else ''}")
        for v in ("variante_a", "variante_b") if v in (resultado or {}) for c in (("titulo", "texto") if _titulo else ("texto",))})
    return aviso, campos, origem


@app.cell(hide_code=True)
def _(M, atual, aviso, campos, gerar, html, mo, origem):
    _canal = atual["canal_contato"]

    def _balao(v, nome):
        _m = M.Variante(titulo=campos.value.get(f"{v}_titulo", ""), texto=campos.value[f"{v}_texto"])
        _erros = M.validar(_m, _canal, oferta=atual['oferta'])
        _rodape = M.BRIEFING["rodape"][_canal]
        _tit = f'<p class="forte">{html.escape(_m.titulo)}</p>' if _m.titulo else ""
        _rod = f'<p class="apoio">{_rodape}</p>' if _rodape else ""
        _status = (f'<p class="vt-ajuste">Ajustar: {html.escape("; ".join(_erros))}</p>' if _erros else
                   f'<p class="apoio">✓ Dentro das regras · {len(_m.texto)} de {M.BRIEFING["3_canal"][_canal]["texto_max"]} caracteres</p>')
        return f'<div><p class="apoio">{nome}</p><div class="vt-balao">{_tit}<p>{html.escape(_m.texto)}</p>{_rod}</div>{_status}</div>'

    if _canal:
        _vs = [v for v in ("variante_a", "variante_b") if f"{v}_texto" in campos.value]
        _nomes = ["Variante A", "Variante B"] if len(_vs) > 1 else ["Para o atendente ler antes da ligação" if _canal == "CS" else "Como o cliente vai ver"]
        _editar = mo.accordion({"Editar o texto": mo.vstack(list(campos.elements.values()))})
        _ia = mo.accordion({"Ver o que a IA recebe": mo.vstack([
            mo.md("Só o que está abaixo. Nome, e-mail, ID, idade e contagens exatas não são enviados."),
            mo.md(f"**Muda a cada pessoa**\n\n```text\n{M.pedido(atual)}\n```"), mo.md(f"**Igual para todos**\n\n```text\n{M.instrucao()}\n```")])})
        b_mensagem = mo.Html(f"""<div class="vt vt-cartao"><div class="vt-linha" style="justify-content:space-between;align-items:center">
          <div><p class="forte">{'Roteiro da ligação' if _canal == 'CS' else 'Mensagem'}</p><p class="apoio">{origem}</p></div>{gerar if M.tem_chave() else ""}</div>
          {aviso if aviso is not None else ''}<div class="vt-conversa">{''.join(_balao(v, n) for v, n in zip(_vs, _nomes))}</div>
          <p class="apoio">Revise antes de usar. O app não envia nada.</p>{_editar}{_ia}</div>""")
    else:
        b_mensagem = mo.Html("")
    return (b_mensagem,)


@app.cell(hide_code=True)
def _(desfazer, mo, s_app, s_renova, s_treinos):
    _voltar = mo.ui.button(label="Desfazer simulação", on_click=lambda _: desfazer(lambda n: n + 1))
    b_simular = mo.accordion({"Simular uma mudança de comportamento": mo.vstack([
        s_treinos, s_app, s_renova, _voltar,
        mo.md("O risco e a decisão são recalculados. A simulação mostra o que anda junto com a saída; não prova que mudar o comportamento evita o cancelamento."),
    ])})
    return (b_simular,)


@app.cell(hide_code=True)
def _(codigo, mo):
    mo.Html(f"<style>:root{{--sel-{codigo}:var(--vt-suave);--sel-{codigo}-tinta:var(--vt-sobre-suave)}}.dark{{--sel-{codigo}:var(--vt-suave);--sel-{codigo}-tinta:var(--vt-sobre-suave)}}</style>")
    return


@app.cell(hide_code=True)
def _(aba, botoes, f_decisao, f_faixa, mo, visiveis):
    mo.stop(aba.value != "Assinantes")
    coluna = (f'<div class="vt-filtros">{f_decisao}{f_faixa}</div><p class="apoio" style="margin:0 0 6px">'
              f'{len(visiveis)} {"pessoa" if len(visiveis) == 1 else "pessoas"}, maior risco primeiro</p><div class="vt-lista">{"".join(str(mo.as_html(b).text) for b in botoes)}</div>')
    mo.Html(f'<div class="vt vt-grade"><div>{coluna}</div><p>Ninguém da amostra atende aos dois filtros. Mude a decisão ou o risco.</p></div>') if visiveis.empty else None
    return (coluna,)


@app.cell(hide_code=True)
def _(aba, b_decisao, b_mensagem, b_risco, b_simular, coluna, mo):
    mo.stop(aba.value != "Assinantes")
    mo.Html(f'<div class="vt vt-grade"><div>{coluna}</div><div class="vt-detalhe">{b_decisao}{b_risco}{b_simular}{b_mensagem}</div></div>')
    return


@app.cell(hide_code=True)
def _(N, aba, milhar, mo, pd):
    mo.stop(aba.value != "Plano do mês")
    _p = pd.read_csv(N.ROOT / "saidas/modelo/plano_contato.csv").fillna("").sort_values("assinantes", ascending=False)
    _contato = _p.canal_contato.ne("")
    _kpi = lambda rot, v, nota: f'<div class="vt-cartao"><p class="apoio">{rot}</p><p class="vt-num" style="font-size:1.8rem">{v}</p><p class="apoio">{nota}</p></div>'
    _nomes = {"WhatsApp": "WhatsApp", "push e e-mail": "Push e e-mail", "CS": "Ligação do CS (piloto)"}
    # Cada linha mostra o canal e, embaixo, o desafio: sem isso, os canais se repetiam sem explicação.
    _ordem = {"WhatsApp": 0, "push e e-mail": 1, "CS": 2}
    _p = _p.assign(_g=_p.canal_contato.map(_ordem).fillna(_p.decisao.str.startswith("controle").map({True: 3, False: 4}))).sort_values(["_g", "assinantes"], ascending=[True, False])
    def _rotulo(l):
        if l.canal_contato:
            return f'<b>{_nomes[l.canal_contato]}</b><br><small class="apoio">{l.oferta[:1].upper() + l.oferta[1:]}</small>'
        if l.decisao.startswith("controle"):
            return '<b>Grupo de controle</b><br><small class="apoio">Sorteado para medir o efeito</small>'
        return '<b>Não contatar</b><br><small class="apoio">Renovação desligada ou anual longe da renovação</small>'
    _linhas = "".join(
        f'<div><span>{_rotulo(l)}</span>'
        f'<div class="vt-barra"><i style="width:{100 * l.assinantes / _p.assinantes.max():.1f}%"></i></div>'
        f'<span class="n forte">{milhar(l.assinantes)}</span><span class="n apoio">{f"R$ {milhar(l.custo_contato_rs)}" if l.canal_contato else "sem custo"}</span></div>' for l in _p.itertuples())
    mo.Html(f"""<div class="vt"><div class="vt-kpis">
      {_kpi("Contatos no mês", milhar(_p[_contato].assinantes.sum()), f"de {milhar(_p.assinantes.sum())} assinantes")}
      {_kpi("Custo dos contatos", f"R$ {milhar(_p.custo_contato_rs.sum())}", "sem contar o custo das ofertas")}
      {_kpi("Saídas esperadas em 60 dias", milhar(_p.saidas_esperadas_60d.sum()), "pela taxa observada no teste")}</div>
      <div class="vt-cartao"><p class="forte">Para onde vai cada assinante</p><div class="vt-plano">{_linhas}</div></div>
      <p class="apoio" style="margin-top:12px">A regra de contato foi validada por Negócios em 17/12/2026: cada perfil recebe o próprio desafio.</p></div>""")
    return


if __name__ == "__main__":
    app.run()
