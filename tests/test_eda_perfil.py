import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/eda'))
from eda_perfil_assinantes import tema_objetivo, dias_semana, marcar_copias, cruzar, juntar

class TestEDA(unittest.TestCase):
    def test_tema_objetivo(self):
        casos={'quero perder uns 10kg':'estetica','Cuidar da saúde mental 🙏':'mente','cuidar da saúde, tô sedentário há anos':'saude','secar ab arriga':'estetica','preciso estar pronto pra maratona':'performance','preciso estar pronta pro casamento':'evento pessoal','treinar junto com meu namorado até a maratona':'social','😂':'sem resposta útil',' OK ':'sem resposta útil','':'sem resposta útil','aprender xadrez':'outro'}
        for texto,tema in casos.items(): self.assertEqual(tema_objetivo(texto),tema,texto)
    def test_dias_semana(self):
        s=pd.Series(['3','3x','3 vezes','todos','',None])
        self.assertEqual(dias_semana(s).astype('Float64').fillna(-1).tolist(),[3,3,3,7,-1,-1])
    def test_pares_distancia(self):
        t=pd.DataFrame({'user_id':['a']*4,'tipo_n':['corrida']*4,'duracao_min':[20]*4,'inicio_dt':pd.to_datetime(['2026-07-01 10:00','2026-07-01 10:02','2026-07-01 10:04','2026-07-01 10:05']),'origem':['app','garmin','app','garmin'],'distancia_km':[3.,3.05,5.,8.]})
        self.assertEqual(marcar_copias(t).tolist(),[False,True,False,False])
    def test_percentual_por_categoria(self):
        a=pd.DataFrame({'x':['a','a','b'],'y':['sim','nao','sim']})
        z=cruzar(a,'x','y')
        self.assertTrue(np.allclose(z.groupby('categoria').pct.sum(),100))
    def test_cardinalidade(self):
        with self.assertRaises(pd.errors.MergeError):
            juntar(pd.DataFrame({'user_id':['a']}),pd.DataFrame({'user_id':['a','a']}))
