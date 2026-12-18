"""Regra de classificação da base de 30/09 (src/segmentacao/classificar_3009.py), sem os dados brutos."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/segmentacao'))


class TestClassificar(unittest.TestCase):
    def test_sem_treino_e_centros_de_0109(self):
        try:
            import classificar_3009 as C
        except Exception as e:  # o módulo da EDA lê caminhos do projeto ao ser importado
            self.skipTest(f'módulo indisponível: {e}')
        rng = np.random.default_rng(0)
        m = pd.DataFrame({'treinos_validos': rng.integers(1, 40, 200),
                          'fracao_ar_livre_validos': rng.random(200),
                          'tempo_assinatura_dias': rng.integers(5, 900, 200)})
        Z = C.K.medidas(m)
        esc = StandardScaler().fit(Z)
        km = KMeans(n_clusters=4, n_init=5, random_state=0).fit(esc.transform(Z))
        nomes = {i: f'g{i}' for i in range(4)}
        novo = pd.concat([m.head(3), pd.DataFrame({'treinos_validos': [0], 'fracao_ar_livre_validos': [np.nan],
                                                   'tempo_assinatura_dias': [30]})], ignore_index=True)
        g = C.classificar(novo, esc, km, nomes)
        self.assertEqual(g.iloc[-1], C.K.SEM_TREINO)
        self.assertEqual(list(g.iloc[:3]), [nomes[r] for r in km.labels_[:3]])


if __name__ == '__main__':
    unittest.main()
