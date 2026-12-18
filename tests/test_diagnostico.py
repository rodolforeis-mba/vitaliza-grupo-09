"""Testa a decomposição da alta do churn com um painel sintético: as causas somam a diferença entre os anos
e a falha de GPS só aparece quando o Android sai mais que o iOS no mesmo mês."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/diagnostico'))
import causas_churn as C  # noqa: E402


def painel(taxa_android_jun26=0.10):
    linhas = []
    for ano in ['2025', '2026']:
        for mm in range(1, 10):
            mes = f'{ano}-{mm:02d}'
            for grupo, n, taxa in [('android', 100, 0.10), ('ios', 100, 0.10), ('aniv', 20, 0.40), ('anual', 200, 0.0)]:
                if ano == '2026' and mm == 4 and grupo in ('android', 'ios'):
                    taxa = 0.15  # choque de preço nos dois sistemas
                if ano == '2026' and mm == 6 and grupo == 'android':
                    taxa = taxa_android_jun26
                if ano == '2026' and grupo == 'aniv':
                    n = 40  # mais anuais no aniversário
                perdas = int(round(n * taxa))
                for i in range(n):
                    linhas.append({'mes': mes, 'plano_atual': 'mensal' if grupo in ('android', 'ios') else 'anual',
                                   'sistema': 'ios' if grupo == 'ios' else 'android',
                                   'aniversario': grupo == 'aniv', 'perda': int(i < perdas)})
    return pd.DataFrame(linhas)


class TestDecomposicao(unittest.TestCase):
    def rodar(self, s):
        with redirect_stdout(io.StringIO()):
            resumo, base, _ = C.decompor(s)
        return resumo.set_index('causa').pp, 100 * (base['2026'] - base['2025'])

    def test_causas_somam_a_diferenca(self):
        pp, dif = self.rodar(painel(0.20))
        self.assertAlmostEqual(pp.sum(), dif, places=9)

    def test_choques_aparecem_na_causa_certa(self):
        pp, _ = self.rodar(painel(0.20))
        self.assertGreater(pp['Mudança de preço do mensal (01/03)'], 0)
        self.assertGreater(pp['Falha de GPS no Android (mai-jun)'], 0)
        self.assertGreater(pp['Mais anuais chegando ao aniversário'], 0)

    def test_sem_diferenca_android_ios_nao_ha_gps(self):
        pp, _ = self.rodar(painel(0.10))
        self.assertNotIn('Falha de GPS no Android (mai-jun)', pp.index)


if __name__ == '__main__':
    unittest.main()
