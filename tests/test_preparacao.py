import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "etapa1"))
from regras import contas_teste, assinantes_pagantes, marcar_pagamentos_duplicados

class RegrasPreparacao(unittest.TestCase):
    def test_dominio_independente_do_plano(self):
        u = pd.DataFrame({"user_id": ["1","2","3","4"], "email": [" X@VITALIZA.COM.BR ","x@externo.com","x@vitaliza.com.br.evil",None]})
        a = pd.DataFrame({"user_id":["1","2","3","4"],"plano_atual":["mensal","cortesia","anual","mensal"]})
        self.assertEqual(contas_teste(u), {"1"})
        self.assertEqual(assinantes_pagantes(a,u).tolist(), [False,False,True,True])

    def test_duplicidade_historica_e_status(self):
        p = pd.DataFrame({"user_id":["1"]*7,"data_local":pd.to_datetime(["2025-01-01","2025-01-01","2026-09-01","2026-09-01","2026-09-01","2026-09-01",None]),"metodo":["cartao","cartao","cartao","cartao","cartao","pix_automatico","cartao"],"valor_centavos":[3990]*7,"status":["aprovado","aprovado","aprovado","aprovado","estornado","aprovado","aprovado"]})
        self.assertEqual(marcar_pagamentos_duplicados(p).tolist(), [False,True,False,True,False,False,False])

if __name__ == "__main__":
    unittest.main()
