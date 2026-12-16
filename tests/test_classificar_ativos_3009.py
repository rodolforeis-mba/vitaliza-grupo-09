import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/segmentacao"))
from classificar_ativos_3009 import classificar_ativos_3009, NOVO_SEM_JANELA


class TestClassificarAtivos3009(unittest.TestCase):
    def setUp(self):
        self.assinaturas = pd.DataFrame({
            "user_id": ["antigo", "novo", "saiu", "interno", "cortesia"],
            "plano_atual": ["mensal", "anual", "mensal", "mensal", "cortesia"],
            "inicio": ["2026-02-01", "2026-09-15", "2026-01-01", "2026-01-01", "2026-01-01"],
            "data_fim": ["", "", "2026-09-20", "", ""],
        })
        self.usuarios = pd.DataFrame({
            "user_id": ["antigo", "novo", "saiu", "interno", "cortesia"],
            "email": ["a@example.com", "b@example.com", "c@example.com",
                      "teste@vitaliza.com.br", "e@example.com"],
        })
        self.grupos = pd.DataFrame({
            "user_id": ["antigo"],
            "grupo": ["Frequentes ao ar livre"],
        })

    def test_preserva_grupo_historico_e_separa_novos_de_setembro(self):
        resultado = classificar_ativos_3009(self.assinaturas, self.usuarios, self.grupos)
        self.assertEqual(len(resultado), 2)
        grupos = resultado.set_index("user_id")["grupo"].to_dict()
        self.assertEqual(grupos["antigo"], "Frequentes ao ar livre")
        self.assertEqual(grupos["novo"], NOVO_SEM_JANELA)

    def test_nao_imputa_grupo_para_reativacao_sem_historico(self):
        assinaturas = pd.concat([
            self.assinaturas,
            pd.DataFrame({"user_id": ["reativado"], "plano_atual": ["mensal"],
                          "inicio": ["2026-03-01"], "data_fim": [""]})
        ], ignore_index=True)
        usuarios = pd.concat([
            self.usuarios,
            pd.DataFrame({"user_id": ["reativado"], "email": ["r@example.com"]})
        ], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "não têm grupo"):
            classificar_ativos_3009(assinaturas, usuarios, self.grupos)

    def test_rejeita_duas_assinaturas_ativas_para_mesma_conta(self):
        assinaturas = pd.concat([
            self.assinaturas,
            pd.DataFrame({"user_id": ["antigo"], "plano_atual": ["anual"],
                          "inicio": ["2026-04-01"], "data_fim": [""]})
        ], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "mais de uma assinatura ativa"):
            classificar_ativos_3009(assinaturas, self.usuarios, self.grupos)


if __name__ == "__main__":
    unittest.main()
