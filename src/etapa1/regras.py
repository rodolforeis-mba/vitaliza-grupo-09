"""Regras compartilhadas de preparação, sem modificar as fontes."""
import pandas as pd

def contas_teste(usuarios):
    """Identificar contas internas exclusivamente pelo domínio de e-mail."""
    email = usuarios["email"].astype("string").str.strip().str.casefold()
    return set(usuarios.loc[email.str.endswith("@vitaliza.com.br", na=False), "user_id"])

def assinantes_pagantes(assinaturas, usuarios):
    """Plano mensal/anual define pagante; domínio identifica conta de teste."""
    return assinaturas.plano_atual.isin(["mensal", "anual"]) & ~assinaturas.user_id.isin(contas_teste(usuarios))
