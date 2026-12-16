import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/modelo'))
from base import ativos, proxima_renovacao
from pontuar import REGRA, decidir, faixa, situacao, sorteio
from treinar import corte


class TestBase(unittest.TestCase):
    def test_ativos_no_retrato(self):
        a = pd.DataFrame({'ini': pd.to_datetime(['2026-07-31', '2026-08-01', '2026-01-01', '2026-01-01']),
                          'fim': pd.to_datetime([None, None, '2026-07-31', '2026-08-01'])})
        self.assertEqual(ativos(a, pd.Timestamp('2026-07-31')).index.tolist(), [0, 3])

    def test_proxima_renovacao(self):
        u = pd.Series(pd.to_datetime(['2026-07-31', '2025-08-10', '2026-06-15']))
        r = proxima_renovacao(u, [False, True, False], pd.Timestamp('2026-07-31'))
        self.assertEqual(r.dt.strftime('%Y-%m-%d').tolist(), ['2026-08-31', '2026-08-10', '2026-08-15'])

    def test_fim_de_mes_nao_encurta_os_ciclos(self):
        r = proxima_renovacao(pd.Series(pd.to_datetime(['2026-01-31'])), [False], pd.Timestamp('2026-03-01'))
        self.assertEqual(r[0], pd.Timestamp('2026-03-31'))


class TestMetricas(unittest.TestCase):
    def test_matriz_no_corte(self):
        c = corte(np.array([1, 0, 1, 0]), np.array([.9, .8, .1, .2]), 2)
        self.assertEqual((c['vp'], c['fp'], c['fn'], c['vn']), (1, 1, 1, 1))
        self.assertEqual((c['precisao'], c['recall']), (.5, .5))


class TestRegra(unittest.TestCase):
    def setUp(self):
        n = 400
        rng = np.random.default_rng(0)
        x = pd.DataFrame({'user_id': [f'u{i}' for i in range(n)], 'score': rng.random(n),
                          'plano': np.where(np.arange(n) % 2, 'mensal', 'anual'),
                          'renovacao_desligada': (np.arange(n) % 5 == 0).astype(int),
                          'dias_ate_renovacao': rng.integers(0, 365, n), 'canal': 'app_store'})
        x['anual_renova_60d'] = (x.plano.eq('anual') & x.dias_ate_renovacao.le(60)).astype(int)
        x['situacao'] = situacao(x)
        self.regra = {**REGRA, 'whatsapp_por_mes': 50, 'cs_por_mes': 3}
        self.r = decidir(x, self.regra)

    def test_respeita_os_tetos(self):
        self.assertEqual(self.r.canal_contato.eq('WhatsApp').sum(), 50)
        self.assertLessEqual(self.r.canal_contato.eq('CS').sum(), 3)

    def test_nao_contata_quem_ja_desligou_nem_anual_longe_da_renovacao(self):
        fora = self.r.renovacao_desligada.eq(1) | self.r.situacao.eq('anual, renova depois de 60 dias')
        self.assertTrue(self.r[fora].decisao.eq('não contatar').all())

    def test_whatsapp_vai_para_os_maiores_riscos_tratados(self):
        t = self.r[self.r.situacao.eq('mensal, renovação ligada') & self.r.grupo_teste.eq('tratado')]
        self.assertGreaterEqual(t[t.canal_contato.eq('WhatsApp')].score.min(), t[t.canal_contato.ne('WhatsApp')].score.max())

    def test_controle_nao_recebe_canal_nem_oferta(self):
        c = self.r[self.r.grupo_teste.eq('controle')]
        self.assertTrue(len(c) and c.canal_contato.eq('').all() and c.oferta.eq('').all())

    def test_preserva_o_canal_de_pagamento(self):
        self.assertTrue(self.r.canal.eq('app_store').all())

    def test_sorteio_fixo_e_faixas(self):
        self.assertTrue((sorteio(['a', 'b'], 42) == sorteio(['a', 'b'], 42)).all())
        self.assertEqual(faixa(np.array([.2, .1, .0999])).tolist(), ['alto', 'médio', 'baixo'])


if __name__ == '__main__':
    unittest.main()
