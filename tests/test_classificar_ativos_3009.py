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
            "inicio": ["2026-02-01", "2026-09-15", "2026-01-01", "2026-01-01", "2026-01-01"],
        })
        self.usuarios = pd.DataFrame({
            "user_id": ["antigo", "novo", "saiu", "interno", "cortesia"],
            "email": ["a@example.com", "b@example.com", "c@example.com",
                      "teste@vitaliza.com.br", "e@example.com"],
        })
        self.eventos = pd.DataFrame([
            ["antigo", "assinatura_iniciada", "2026-02-01T10:00:00", "mensal"],
            ["antigo", "renovacao_automatica_desligada", "2026-09-10T10:00:00", ""],
            ["novo", "assinatura_iniciada", "2026-09-15T10:00:00", "anual"],
            ["saiu", "assinatura_iniciada", "2026-01-01T10:00:00", "mensal"],
            ["saiu", "assinatura_expirada", "2026-09-20T10:00:00", ""],
            ["interno", "assinatura_iniciada", "2026-01-01T10:00:00", "mensal"],
            ["cortesia", "assinatura_iniciada", "2026-01-01T10:00:00", "cortesia"],
        ], columns=["user_id", "evento", "data_hora", "plano"])
        self.grupos = pd.DataFrame({
            "user_id": ["antigo"],
            "grupo": ["Frequentes ao ar livre"],
        })

    def test_preserva_grupo_historico_e_separa_novos_de_setembro(self):
        resultado = classificar_ativos_3009(
            self.assinaturas, self.usuarios, self.eventos, self.grupos
        )
        self.assertEqual(len(resultado), 2)
        grupos = resultado.set_index("user_id")["grupo"].to_dict()
        self.assertEqual(grupos["antigo"], "Frequentes ao ar livre")
        self.assertEqual(grupos["novo"], NOVO_SEM_JANELA)

    def test_usa_eventos_e_ignora_retrato_de_status(self):
        assinaturas = self.assinaturas.copy()
        assinaturas["status_atual"] = "cancelada"
        resultado = classificar_ativos_3009(
            assinaturas, self.usuarios, self.eventos, self.grupos
        )
        self.assertEqual(set(resultado.user_id), {"antigo", "novo"})

    def test_converte_utc_para_brasilia_antes_do_corte(self):
        assinaturas = pd.DataFrame({
            "user_id": ["fim_23h", "fim_01h"],
            "inicio": ["2026-02-01", "2026-02-01"],
        })
        usuarios = pd.DataFrame({
            "user_id": ["fim_23h", "fim_01h"],
            "email": ["a@example.com", "b@example.com"],
        })
        eventos = pd.DataFrame([
            ["fim_23h", "assinatura_iniciada", "2026-02-01T10:00:00Z", "mensal"],
            ["fim_23h", "assinatura_expirada", "2026-10-01T02:00:00Z", ""],
            ["fim_01h", "assinatura_iniciada", "2026-02-01T10:00:00Z", "mensal"],
            ["fim_01h", "assinatura_expirada", "2026-10-01T04:00:00Z", ""],
        ], columns=self.eventos.columns)
        grupos = pd.DataFrame({
            "user_id": ["fim_23h", "fim_01h"],
            "grupo": ["Frequentes ao ar livre", "Frequentes ao ar livre"],
        })
        resultado = classificar_ativos_3009(assinaturas, usuarios, eventos, grupos)
        self.assertEqual(set(resultado.user_id), {"fim_01h"})

    def test_nao_imputa_grupo_para_reativacao_sem_historico(self):
        assinaturas = pd.concat([
            self.assinaturas,
            pd.DataFrame({"user_id": ["reativado"], "inicio": ["2026-03-01"]})
        ], ignore_index=True)
        usuarios = pd.concat([
            self.usuarios,
            pd.DataFrame({"user_id": ["reativado"], "email": ["r@example.com"]})
        ], ignore_index=True)
        eventos = pd.concat([
            self.eventos,
            pd.DataFrame([["reativado", "assinatura_iniciada", "2026-03-01T10:00:00", "mensal"]],
                         columns=self.eventos.columns)
        ], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "não têm grupo"):
            classificar_ativos_3009(assinaturas, usuarios, eventos, self.grupos)

    def test_rejeita_duas_assinaturas_para_mesma_conta(self):
        assinaturas = pd.concat([
            self.assinaturas,
            pd.DataFrame({"user_id": ["antigo"], "inicio": ["2026-04-01"]})
        ], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "user_id duplicado"):
            classificar_ativos_3009(assinaturas, self.usuarios, self.eventos, self.grupos)


if __name__ == "__main__":
    unittest.main()
