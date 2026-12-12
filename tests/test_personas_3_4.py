import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/personas'))
from personas_3_4 import wilson, situacao_setembro, motivo_saida, valor_mensal


class TestPersonas34(unittest.TestCase):
    def test_wilson(self):
        inf, sup = wilson([10], [100])
        self.assertAlmostEqual(inf[0], 5.52, places=2)
        self.assertAlmostEqual(sup[0], 17.44, places=2)

    def test_situacao_setembro(self):
        plano = pd.Series(['mensal', 'anual', 'anual', 'anual'])
        inicio = pd.to_datetime(pd.Series(['2026-03-10', '2025-09-05', '2026-09-01', '2025-04-01']))
        self.assertEqual(situacao_setembro(plano, inicio).tolist(),
                         ['mensal', 'anual no aniversário', 'anual fora do aniversário', 'anual fora do aniversário'])

    def test_motivo_pelo_ultimo_evento(self):
        e = pd.DataFrame({'user_id': ['a', 'a', 'b', 'c'],
                          'evento': ['cancelamento_web', 'assinatura_expirada', 'assinatura_expirada', 'chargeback'],
                          'detalhe': ['', '', 'falha_pagamento', ''],
                          'dt': pd.to_datetime(['2026-09-02', '2026-09-20', '2026-09-10', '2026-09-11'])})
        self.assertEqual(motivo_saida(e).to_dict(), {'a': 'decisão do assinante', 'b': 'falha de pagamento', 'c': 'falha de pagamento'})

    def test_valor_mensal_sem_duplicadas(self):
        p = pd.DataFrame({'user_id': ['a', 'a', 'a', 'b', 'b'],
                          'data_hora': ['2026-06-01T10:00:00Z', '2026-08-01T10:00:00Z', '2026-08-01T10:00:00Z', '2025-10-01 09:00:00', '2026-09-05 09:00:00'],
                          'valor': ['34.90', '39.90', '39.90', 'R$ 299,90', 'R$ 299,90'],
                          'metodo': ['app_store'] * 3 + ['cartao'] * 2, 'status': ['aprovado'] * 5}).astype('string')
        mensal, ultimo = valor_mensal(p, ['a', 'b'], ['mensal', 'anual'])
        self.assertEqual(ultimo.tolist(), [39.9, 299.9])
        np.testing.assert_allclose(mensal, [39.9, 299.9 / 12])


if __name__ == '__main__':
    unittest.main()
