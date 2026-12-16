"""Classifica a população pagante ativa em 30/09 usando os grupos do modelo treinado em 01/09.

Os assinantes ativos em 30/09 que já pertenciam à coorte de 01/09 mantêm o grupo
produzido pelo modelo revisado do item 3.3. Quem iniciou a assinatura em setembro
recebe uma categoria separada, pois julho/agosto antecedem a assinatura e não são
uma janela válida de comportamento. Não atribuir zero de uso pré-assinatura nem
forçar essas pessoas a um cluster.

Execução da raiz: python src/segmentacao/classificar_ativos_3009.py
Requer dados/brutos/ e a saída privada de src/segmentacao/kmeans_3_3.py.
"""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "dados/brutos"
GRUPOS = ROOT / "dados/processados/segmentacao/grupos_assinantes.csv"
PROC = ROOT / "dados/processados/segmentacao/classificacao_3009_assinantes.csv"
OUT = ROOT / "saidas/segmentacao/classificacao_3009_resumo.csv"

OBS = pd.Timestamp("2026-09-01")
CORTE = pd.Timestamp("2026-10-01")
N_ESPERADO = 14753
NOVO_SEM_JANELA = "Novo em setembro · sem janela comparável"

sys.path.insert(0, str(ROOT / "src/etapa1"))
from regras import assinantes_pagantes


def classificar_ativos_3009(assinaturas, usuarios, grupos):
    """Retorna uma linha por assinante ativo no corte, sem expor IDs em saídas agregadas."""
    s = assinaturas.copy()
    s["inicio_dt"] = pd.to_datetime(s["inicio"], errors="coerce")
    s["fim_dt"] = pd.to_datetime(s["data_fim"], errors="coerce")

    elegivel = assinantes_pagantes(s, usuarios)
    ativo = (
        elegivel
        & s["inicio_dt"].notna()
        & s["inicio_dt"].lt(CORTE)
        & (s["fim_dt"].isna() | s["fim_dt"].ge(CORTE))
    )
    base = s.loc[ativo, ["user_id", "inicio_dt"]].copy()
    if base["user_id"].duplicated().any():
        duplicados = int(base["user_id"].duplicated(keep=False).sum())
        raise ValueError(
            f"{duplicados} linhas pertencem a usuários com mais de uma assinatura ativa; "
            "resolver a cardinalidade antes de classificar."
        )

    g = grupos[["user_id", "grupo"]].copy()
    if g["user_id"].duplicated().any():
        raise ValueError("A tabela de grupos contém user_id duplicado.")
    base = base.merge(g, on="user_id", how="left", validate="one_to_one", indicator=True)
    base["entrou_em_setembro"] = base["inicio_dt"].ge(OBS)

    novos = base["entrou_em_setembro"]
    base.loc[novos, "grupo"] = NOVO_SEM_JANELA
    base["origem_classificacao"] = "grupo do modelo de 01/09"
    base.loc[novos, "origem_classificacao"] = "sem janela pré-assinatura comparável"

    sem_grupo = base["grupo"].isna()
    if sem_grupo.any():
        n = int(sem_grupo.sum())
        raise ValueError(
            f"{n} assinantes ativos iniciaram antes de setembro, mas não têm grupo na coorte "
            "de 01/09. Investigar reativação, histórico e cardinalidade; não imputar grupo."
        )

    base = base.drop(columns=["_merge"])
    if base["user_id"].duplicated().any() or base["grupo"].isna().any():
        raise AssertionError("A classificação final não é completa e única.")
    return base


def executar():
    assinaturas = pd.read_csv(RAW / "assinaturas.csv", dtype="string", keep_default_na=False)
    usuarios = pd.read_csv(RAW / "usuarios.csv", dtype="string", keep_default_na=False)
    grupos = pd.read_csv(GRUPOS, dtype={"user_id": "string"})
    print("assinaturas lidas:", len(assinaturas))
    print("usuários lidos:", len(usuarios))
    print("grupos históricos:", len(grupos))

    classificados = classificar_ativos_3009(assinaturas, usuarios, grupos)
    if len(classificados) != N_ESPERADO:
        raise ValueError(
            f"Base ativa divergente: {len(classificados):,}; esperado {N_ESPERADO:,} pelo enunciado. "
            "Não publicar agregados até reconciliar a regra e as fontes."
        )
    print("assinaturas ativas após filtros:", len(classificados))
    print("IDs únicos:", classificados["user_id"].nunique())
    print("novos de setembro sem janela comparável:",
          int(classificados["grupo"].eq(NOVO_SEM_JANELA).sum()))

    PROC.parent.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    classificados.to_csv(PROC, index=False)
    resumo = (
        classificados.groupby(["grupo", "origem_classificacao"], dropna=False)
        .size().rename("assinantes").reset_index()
    )
    resumo["pct_base"] = 100 * resumo["assinantes"] / len(classificados)
    resumo.to_csv(OUT, index=False)
    print(resumo.to_string(index=False))
    print("total classificado:", len(classificados))
    print("Saída por assinante mantida apenas em dados/processados/; no Git ficam apenas agregados.")


if __name__ == "__main__":
    executar()
