import json
import os
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/app'))
import mensagem as M
import nucleo as N

X = N.carregar_amostra()
REGRA = json.loads((ROOT / "src/modelo/regra_contato.json").read_text(encoding="utf-8"))


def linha(canal):
    return X[X.canal_contato.eq(canal)].iloc[0].to_dict()


def variante(texto, titulo=''):
    return M.Variante(titulo=titulo, texto=texto)


class Cliente:
    """Faz o papel da API: devolve respostas prontas e guarda o que foi pedido."""
    def __init__(self, *respostas, motivo='end_turn'):
        self.respostas, self.pedidos, self.motivo, self.messages = list(respostas), [], motivo, self

    def parse(self, **k):
        self.pedidos.append(k)
        v = variante(self.respostas.pop(0))
        return SimpleNamespace(stop_reason=self.motivo, parsed_output=M.Mensagens(variante_a=v, variante_b=v),
                               usage=SimpleNamespace(input_tokens=1000, output_tokens=200))


class TestAmostra(unittest.TestCase):
    def test_amostra_publicada_e_sintetica_sem_identificadores(self):
        bruto = pd.read_csv(N.DEMO / 'amostra.csv')
        self.assertFalse({'user_id', 'assinatura_id', 'ini', 'fim', 'proxima_renovacao', 'nome', 'email', 'sorteio'} & set(bruto.columns))
        self.assertTrue(bruto.origem_dados.eq('SINTÉTICO').all())
        self.assertEqual(len(bruto), 135)
        self.assertTrue(bruto.codigo.is_unique)
        self.assertTrue(bruto.idade.isin([25, 35, 45, 55, 65]).all())
        self.assertTrue((bruto.dias_ate_renovacao % 5).eq(0).all())
        self.assertEqual(set(bruto.persona), set(M.BRIEFING['1_segmento']))

    def test_modelo_remontado_confere_com_o_treinado(self):
        arq = ROOT / 'dados/processados/modelo/modelo.joblib'
        if not arq.exists():
            self.skipTest('modelo treinado fica fora do Git')
        import joblib
        p = joblib.load(arq)['modelo'].predict_proba(X[N.ATRIBUTOS])[:, 1]
        self.assertLess(abs(p - X.score).max(), 1e-9)


class TestSimulacao(unittest.TestCase):
    def test_sem_mudanca_mantem_o_score(self):
        for l in X.head(30).to_dict('records'):
            s = N.simular(l, l['treinos_30d'], l['sessoes_app_mes'], l['renovacao_desligada'])
            self.assertAlmostEqual(s['score'], l['score'], places=3)
            self.assertEqual(s['decisao'], l['decisao'])

    def test_desligar_a_renovacao_tira_do_contato(self):
        l = linha('WhatsApp')
        s = N.simular(l, l['treinos_30d'], l['sessoes_app_mes'], True)
        self.assertEqual((s['decisao'], s['canal_contato']), ('não contatar', ''))
        self.assertGreater(s['score'], l['score'])


class TestMensagem(unittest.TestCase):
    def test_so_vai_para_a_ia_o_que_foi_aprovado(self):
        l = {**linha('WhatsApp'), 'nome': 'Fulano de Tal', 'email': 'fulano@x.com', 'user_id': 'u_000001'}
        self.assertEqual(list(M.dados_permitidos(l)), M.BRIEFING['5_dados_permitidos'])
        p = M.pedido(l) + M.instrucao()
        for proibido in ['Fulano', 'fulano@x.com', 'u_000001', l['codigo'], str(l['idade'])]:
            self.assertNotIn(proibido, p)

    def test_prompt_muda_com_segmento_risco_e_uso(self):
        l = linha('WhatsApp')
        base = M.pedido(l)
        for campo, valor in [('persona', 'Sem treino' if l['persona'] != 'Sem treino' else 'Novos'), ('faixa', 'baixo'), ('score', 0.99), ('plano', 'anual'),
                             ('treinos_30d', 20 if l['treinos_30d'] < 13 else 0), ('objetivo', 'mente' if l['objetivo'] != 'mente' else 'social')]:
            self.assertNotEqual(base, M.pedido({**l, campo: valor}), campo)

    def test_briefing_cobre_todas_as_personas_ofertas_e_canais(self):
        self.assertEqual(set(X.persona) - set(M.BRIEFING['1_segmento']), set())
        for l in X[X.canal_contato.ne('')].to_dict('records'):
            M.pedido(l)
            m = M.texto_modelo(l)['variante_a']
            self.assertEqual(M.validar(M.Variante(**m), l['canal_contato'], oferta=l['oferta']), [])

    def test_mensagens_salvas_sao_da_amostra_sintetica_e_valem_para_o_prompt_atual(self):
        prontas, contatos = N.mensagens_prontas(), X[X.canal_contato.ne('')]
        self.assertEqual(set(prontas), set(contatos.codigo))
        self.assertTrue(all(c.startswith('A-') for c in prontas))
        textos = []
        for l in contatos.to_dict('records'):
            m = prontas[l['codigo']]
            self.assertEqual(m['prompt'], M.impressao(l), l['codigo'])
            for v in ('variante_a', 'variante_b'):
                self.assertEqual(M.validar(M.Variante(**m[v]), l['canal_contato'], oferta=l['oferta']), [], l['codigo'])
                textos.append(m[v]['texto'])
        self.assertEqual(len(textos), len(set(textos)))

    def test_cada_persona_recebe_o_proprio_desafio(self):
        por_persona = REGRA['oferta_mensal_por_persona']
        mensais = X[X.decisao.eq('contatar')]
        self.assertFalse(mensais.empty)
        for l in mensais.itertuples():
            self.assertEqual(l.oferta, por_persona[l.persona], l.codigo)
        self.assertEqual(set(por_persona), set(M.BRIEFING['1_segmento']))
        self.assertTrue(set(por_persona.values()) <= set(M.BRIEFING['2_objetivo']))

    def test_amostra_sintetica_coerente_com_a_persona(self):
        bruto = pd.read_csv(N.DEMO / 'amostra.csv')
        sem = bruto[bruto.persona.eq('Sem treino')]
        self.assertTrue(sem.treinos_30d.add(sem.treinos_31_60d).eq(0).all())
        self.assertEqual(set(bruto.persona), {'Treino em ambiente fechado', 'Frequentes ao ar livre', 'Esporádicos ao ar livre', 'Novos', 'Sem treino'})
        self.assertTrue(bruto[bruto.tempo_casa_dias.lt(30)].persona.eq('Novos').all())
        self.assertTrue(bruto[bruto.plano.eq('mensal')].dias_ate_renovacao.le(30).all())
        self.assertEqual(set(X.canal_contato) - {''}, {'WhatsApp', 'push e e-mail', 'CS'})

    def test_sem_contato_nao_gera(self):
        with self.assertRaises(M.SemMensagem):
            M.pedido(linha(''))

    def test_validacao_barra_o_que_o_briefing_proibe(self):
        bom = 'Topa um desafio de 6 semanas? Abra o app e comece no seu ritmo.'
        self.assertEqual(M.validar(variante(bom), 'WhatsApp', oferta='desafio de 6 semanas'), [])
        for ruim in ['Desafio com 30% de desconto', 'Última chance de entrar no desafio', 'Antes de cancelar, veja o desafio', 'Oi, [nome]! Veja o desafio',
                     'Desafio para emagrecer', 'Percebemos que você sumiu. Desafio!', 'x' * 301, 'Abra o app hoje', '']:
            self.assertTrue(M.validar(variante(ruim), 'WhatsApp', oferta='desafio de 6 semanas'), ruim)
        self.assertEqual(M.validar(variante('Conheça o programa de boas-vindas no app.'), 'WhatsApp', oferta='programa de boas-vindas'), [])
        self.assertTrue(M.validar(variante('Conheça um desafio novo no app.'), 'WhatsApp', oferta='programa de boas-vindas'))
        self.assertTrue(M.validar(variante('Desafio para quem corre ou pedala. Corra no seu ritmo.'), 'WhatsApp', oferta='desafio de 6 semanas'))

    def test_reprovada_pede_uma_correcao_e_soma_o_custo(self):
        l = linha('WhatsApp')
        c = Cliente('Desafio com desconto', f"Topa o {l['oferta']}? Abra o app e comece no seu ritmo.")
        r = M.gerar(l, c)
        self.assertEqual((r['tentativas'], len(c.pedidos), r['tokens_entrada']), (2, 2, 2000))
        self.assertIn('termo proibido', c.pedidos[1]['messages'][0]['content'])
        self.assertFalse(any(r['erros'].values()))
        self.assertAlmostEqual(r['custo_rs'], (2000 * 0.10 + 400 * 0.50) / 1e6 * 5.71)

    def test_segunda_reprovacao_volta_com_o_erro_visivel(self):
        r = M.gerar(linha('WhatsApp'), Cliente('Desafio com desconto', 'Desafio com brinde'))
        self.assertTrue(r['erros']['variante_a'])

    def test_recusa_ou_corte_vira_aviso(self):
        with self.assertRaises(M.SemMensagem):
            M.gerar(linha('WhatsApp'), Cliente('Desafio', motivo='refusal'))

    def test_le_a_chave_do_env(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, clear=True):
            arq = Path(d) / '.env'
            arq.write_text('ANTHROPIC_API_KEY=\n')
            M.ler_env(arq)
            self.assertNotIn('ANTHROPIC_API_KEY', os.environ)
            arq.write_text('OUTRA=1\nANTHROPIC_API_KEY = "valor-de-teste"\n')
            M.ler_env(arq)
            self.assertEqual(os.environ['ANTHROPIC_API_KEY'], 'valor-de-teste')


if __name__ == '__main__':
    unittest.main()
