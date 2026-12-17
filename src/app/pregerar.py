"""Opcional: gera pela API as mensagens da amostra e salva em demonstracao/mensagens.json.

As mensagens salvas para a amostra sintética foram escritas pelo Claude no Claude Code, com o mesmo prompt, sem chamada à API.
Este script é opcional e gera pela API as que faltarem para a amostra fictícia.

Precisa da chave no .env. Executar da raiz: python src/app/pregerar.py [quantidade]
Só gera para quem não tem mensagem ou teve o prompt alterado. Para refazer todas pela API, apague o arquivo antes.
"""
import json
import sys

import mensagem as M
import nucleo as N


def executar(limite=None):
    x = N.carregar_amostra()
    x = x[x.canal_contato.ne('')]
    prontas = N.mensagens_prontas()
    faltam = [l for l in x.to_dict('records') if prontas.get(l['codigo'], {}).get('prompt') != M.impressao(l)][:limite]
    registros = x.to_dict('records')
    ja_prontas = sum(prontas.get(l['codigo'], {}).get('prompt') == M.impressao(l) for l in registros)
    print(f'contatos na amostra: {len(x)} | já prontas: {ja_prontas} | a gerar: {len(faltam)}')
    for l in faltam:
        try:
            prontas[l['codigo']] = M.gerar(l)
        except M.SemMensagem as e:
            print(f"{l['codigo']}: {e}")
            break
        N.MENSAGENS.write_text(json.dumps(prontas, ensure_ascii=False, indent=1), encoding='utf-8')
    if v := [m for m in prontas.values() if 'custo_rs' in m]:
        print(f"geradas pela API: {len(v)} | reprovadas na validação: {sum(any(m['erros'].values()) for m in v)} | custo total: R$ {sum(m['custo_rs'] for m in v):.4f}"
              f" | média por pessoa: {sum(m['tokens_entrada'] for m in v) / len(v):.0f} tokens de entrada e {sum(m['tokens_saida'] for m in v) / len(v):.0f} de saída")


if __name__ == '__main__':
    executar(int(sys.argv[1]) if len(sys.argv) > 1 else None)
