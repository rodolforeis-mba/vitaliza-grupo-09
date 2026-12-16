"""Classifica a população pagante ativa em 30/09 usando os grupos do modelo treinado em 01/09.

A situação da assinatura e o plano em 30/09 são reconstruídos pelos eventos até
01/10/2026, em horário de Brasília. assinaturas.csv é usado apenas para obter a
data histórica de início e a lista de contas; seu status_atual/data_fim não
definem a situação histórica.

Quem iniciou em setembro recebe categoria própria: julho/agosto antecedem a
assinatura e não são janela válida de comportamento. Não imputar zero pré-assinatura.
Execução da raiz: python src/segmentacao/classificar_ativos_3009.py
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
from regras import contas_teste


def horario_brasilia(serie):
    """Lojas registram UTC com Z; horários sem Z já estão em Brasília."""
    s = serie.astype("string")
    dt = pd.to_datetime(
        s.str.replace("Z", "", regex=False).str.replace("T", " ", regex=False),
        format="mixed",
        errors="coerce",
    )
    return dt - pd.to_timedelta(s.str.endswith("Z", na=False).astype(int) * 3, unit="h")


def classificar_ativos_3009(assinaturas, usuarios, eventos, grupos):
    """Retorna uma linha por pagante ativo no corte, sem expor IDs nas saídas agregadas."""
    a = assinaturas[["user_id", "inicio"]].copy()
    if a["user_id"].duplicated().any():
        raise ValueError("assinaturas.csv tem user_id duplicado; revisar cardinalidade.")
    a["inicio_dt"] = pd.to_datetime(a["inicio"], errors="coerce")
    if a["inicio_dt"].isna().any():
        raise ValueError("Há contas sem data de início em assinaturas.csv.")

    e = eventos.copy()
    e["dt"] = horario_brasilia(e["data_hora"])
    e = e[e["dt"].notna() & e["dt"].lt(CORTE)].copy()

    eventos_status = e[e["evento"].isin(["assinatura_iniciada", "renovacao", "assinatura_expirada"])]
    ultimo_status = (
        eventos_status.sort_values("dt", kind="stable")
        .drop_duplicates("user_id", keep="last")
    )
    status_ids = set(ultimo_status["user_id"])
    ativos_ids = set(ultimo_status.loc[ultimo_status["evento"].ne("assinatura_expirada"), "user_id"])

    eventos_plano = e[
        e["evento"].isin(["assinatura_iniciada", "renovacao"])
        & e["plano"].astype("string").str.strip().ne("")
    ]
    ultimo_plano = (
        eventos_plano.sort_values("dt", kind="stable")
        .drop_duplicates("user_id", keep="last")
    )
    pagantes_ids = set(ultimo_plano.loc[ultimo_plano["plano"].isin(["mensal", "anual"]), "user_id"])
    sem_status = pagantes_ids - status_ids
    if sem_status:
        raise ValueError(f"{len(sem_status)} contas com plano pago não têm evento de status até o corte.")

    ids_contas = set(a["user_id"])
    ids_usuarios = set(usuarios["user_id"])
    teste_ids = contas_teste(usuarios)
    candidatos = ativos_ids & pagantes_ids
    sem_conta = candidatos - ids_contas
    if sem_conta:
        raise ValueError(f"{len(sem_conta)} pagantes ativos nos eventos não têm linha em assinaturas.csv.")
    sem_usuario = candidatos - ids_usuarios
    if sem_usuario:
        raise ValueError(f"{len(sem_usuario)} pagantes ativos nos eventos não têm linha em usuarios.csv.")

    elegiveis = candidatos - teste_ids
    base = a[a["user_id"].isin(elegiveis)].copy()
    if base["inicio_dt"].ge(CORTE).any():
        raise ValueError("Há conta ativa pelos eventos com início posterior ao corte; revisar o histórico.")
    if base["user_id"].duplicated().any():
        raise ValueError("A população elegível contém user_id duplicado.")

    g = grupos[["user_id", "grupo"]].copy()
    if g["user_id"].duplicated().any():
        raise ValueError("A tabela de grupos contém user_id duplicado.")
    base = base.merge(g, on="user_id", how="left", validate="one_to_one")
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

    base = base.drop(columns=["inicio"])
    if base["user_id"].duplicated().any() or base["grupo"].isna().any():
        raise AssertionError("A classificação final não é completa e única.")
    return base


def executar():
    assinaturas = pd.read_csv(RAW / "assinaturas.csv", dtype="string", keep_default_na=False)
    usuarios = pd.read_csv(RAW / "usuarios.csv", dtype="string", keep_default_na=False)
    eventos = pd.read_csv(RAW / "eventos_assinatura.csv", dtype="string", keep_default_na=False)
    grupos = pd.read_csv(GRUPOS, dtype={"user_id": "string"})
    print("assinaturas lidas:", len(assinaturas))
    print("usuários lidos:", len(usuarios))
    print("eventos lidos:", len(eventos))
    print("grupos históricos:", len(grupos))

    classificados = classificar_ativos_3009(assinaturas, usuarios, eventos, grupos)
    if len(classificados) != N_ESPERADO:
        raise ValueError(
            f"Base ativa divergente: {len(classificados):,}; esperado {N_ESPERADO:,} pelo enunciado. "
            "Não publicar agregados até reconciliar a regra e as fontes."
        )
    print("assinantes pagantes ativos em 30/09:", len(classificados))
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
