"""Gera com a IA as mensagens da amostra e salva em demonstracao/mensagens.json, para o app abrir sem chave.

Precisa da chave no .env. Executar da raiz: python src/app/pregerar.py [quantidade]
Retoma de onde parou: quem já tem mensagem não é gerado de novo.
"""
import json
import sys

import mensagem as M
import nucleo as N


def executar(limite=None):
    x = N.carregar_amostra()
    x = x[x.canal_contato.ne('')]
    prontas = N.mensagens_prontas()
    faltam = [l for l in x.to_dict('records') if l['codigo'] not in prontas][:limite]
    print(f'contatos na amostra: {len(x)} | já prontas: {len(prontas)} | a gerar: {len(faltam)}')
    for l in faltam:
        try:
            prontas[l['codigo']] = M.gerar(l)
        except M.SemMensagem as e:
            print(f"{l['codigo']}: {e}")
            break
        N.MENSAGENS.write_text(json.dumps(prontas, ensure_ascii=False, indent=1), encoding='utf-8')
    if prontas:
        v = list(prontas.values())
        print(f"prontas: {len(v)} | reprovadas na validação: {sum(any(m['erros'].values()) for m in v)} | custo total: R$ {sum(m['custo_rs'] for m in v):.4f}"
              f" | média por pessoa: {sum(m['tokens_entrada'] for m in v) / len(v):.0f} tokens de entrada e {sum(m['tokens_saida'] for m in v) / len(v):.0f} de saída")


if __name__ == '__main__':
    executar(int(sys.argv[1]) if len(sys.argv) > 1 else None)
