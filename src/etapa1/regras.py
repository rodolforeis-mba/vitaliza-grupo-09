"""Regras compartilhadas de preparação, sem modificar as fontes."""
import pandas as pd

def contas_teste(usuarios):
    """Identificar contas internas exclusivamente pelo domínio de e-mail."""
    email = usuarios["email"].astype("string").str.strip().str.casefold()
    return set(usuarios.loc[email.str.endswith("@vitaliza.com.br", na=False), "user_id"])

def assinantes_pagantes(assinaturas, usuarios):
    """Plano mensal/anual define pagante; domínio identifica conta de teste."""
    return assinaturas.plano_atual.isin(["mensal", "anual"]) & ~assinaturas.user_id.isin(contas_teste(usuarios))

def marcar_pagamentos_duplicados(pagamentos, data_col="data_local", valor_col="valor_centavos"):
    """Marca somente cópias excedentes de aprovações, em todo o histórico.
    Não confunde tentativas recusadas, estornos ou cobranças em outros instantes.
    Chaves incompletas não são deduplicadas automaticamente.
    """
    cols = ["user_id", data_col, "metodo", valor_col]
    completos = pagamentos[cols].notna().all(axis=1)
    completos &= pagamentos.user_id.astype("string").str.strip().ne("").fillna(False)
    completos &= pagamentos.metodo.astype("string").str.strip().ne("").fillna(False)
    elegiveis = pagamentos.status.eq("aprovado") & completos
    resultado = pd.Series(False, index=pagamentos.index, dtype=bool)
    resultado.loc[elegiveis] = pagamentos.loc[elegiveis].duplicated(cols, keep="first").to_numpy()
    return resultado
