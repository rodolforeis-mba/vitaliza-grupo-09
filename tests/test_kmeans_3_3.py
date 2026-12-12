import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/segmentacao'))
from kmeans_3_3 import medidas, nomear, renovacao_desligada


class TestKMeans33(unittest.TestCase):
    def test_medidas(self):
        t = pd.DataFrame({'treinos_validos': [0, 4, 9], 'fracao_ar_livre_validos': [np.nan, .5, 1.], 'tempo_assinatura_dias': [0, 9, 99]})
        m = medidas(t)
        self.assertEqual(m[:, 0].tolist(), [0, 2, 3])
        self.assertAlmostEqual(m[2, 2], np.log(100))

    def test_nomear_independe_da_numeracao(self):
        p = pd.DataFrame({'pct_ate_90d': [.02, .99, .09, .10], 'ar_livre': [.88, .71, .14, .81], 'treinos': [6, 10, 18, 25]}, index=[3, 1, 2, 0])
        self.assertEqual(nomear(p), {1: 'Novos', 2: 'Treino em ambiente fechado', 0: 'Frequentes ao ar livre', 3: 'Esporádicos ao ar livre'})

    def test_renovacao_vale_o_ultimo_evento_antes_da_data(self):
        e = pd.DataFrame({'user_id': ['a', 'a', 'b', 'b', 'c'],
                          'evento': ['assinatura_iniciada', 'renovacao_automatica_desligada', 'renovacao_automatica_desligada', 'renovacao_automatica_religada', 'renovacao_automatica_desligada'],
                          'data_hora': ['2026-01-01 10:00:00', '2026-08-31 20:00:00', '2026-05-01 10:00:00', '2026-06-01 10:00:00', '2026-09-01T02:00:00Z']})
        # c desligou em 31/08 23h no horário de Brasília: o evento da loja vem em UTC
        self.assertEqual(renovacao_desligada(e, ['a', 'b', 'c', 'd']).tolist(), [True, False, True, False])


if __name__ == '__main__':
    unittest.main()
