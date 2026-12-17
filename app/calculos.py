"""Cálculos do painel em Streamlit, separados da interface para poderem ser testados.

Os números são os mesmos das medidas DAX (powerbi/medidas.dax): acessos são um estoque,
então os indicadores usam sempre um mês, e nunca a soma de vários meses.
"""

import itertools

import pandas as pd

from etl.config import AMOSTRA
from etl.modelo import construir, ler_es


def carregar_tabela(pasta=AMOSTRA) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Monta o modelo a partir da amostra e devolve (fato com as dimensões, totais por UF)."""
    brasil = pd.read_csv(pasta / "brasil_uf_mes.csv")
    municipios = pd.read_csv(pasta / "ibge_municipios_es.csv", dtype={"codigo_ibge": str})
    t = construir(ler_es(pasta), brasil, municipios)
    df = (
        t["fato_acessos"]
        .merge(t["dim_municipio"], on="codigo_ibge")
        .merge(t["dim_empresa"], on="cnpj")
        .merge(t["dim_tecnologia"], on="id_tecnologia")
        .merge(t["dim_faixa_velocidade"][["id_faixa", "faixa_velocidade", "ordem"]], on="id_faixa")
        .merge(t["dim_perfil"], on="id_perfil")
    )
    df["mes"] = df["data_mes"].str[:7]
    return df, t["fato_brasil_uf"]


def mes_anterior(mes: str, meses: int = 1) -> str:
    return (pd.Period(mes, "M") - meses).strftime("%Y-%m")


def indicadores(df: pd.DataFrame, mes: str, populacao: int) -> dict:
    """KPIs do mês escolhido. `df` já vem filtrado (perfil, municípios); `populacao` é a do recorte."""
    por_mes = df.groupby("mes")["acessos"].sum()
    atual = df[df["mes"] == mes]
    total = int(atual["acessos"].sum())

    def variacao(outro: str):
        base = por_mes.get(outro)
        return total / base - 1 if base else None

    empresas = atual["cnpj"].nunique()
    empresas_antes = df.loc[df["mes"] == mes_anterior(mes), "cnpj"].nunique()
    return {
        "acessos": total,
        "variacao_mes": variacao(mes_anterior(mes)),
        "variacao_ano": variacao(mes_anterior(mes, 12)),
        "pct_fibra": atual.loc[atual["eh_fibra"] == 1, "acessos"].sum() / total if total else 0,
        "velocidade_media": atual["acessos_x_mbps"].sum() / total if total else 0,
        "por_100_hab": total / populacao * 100 if populacao else 0,
        "empresas": int(empresas),
        "mes_incompleto": 0 < empresas < empresas_antes * 0.95,
    }


def evolucao(df: pd.DataFrame) -> pd.DataFrame:
    """Acessos totais e em fibra por mês."""
    total = df.groupby("mes")["acessos"].sum().rename("Todos os acessos")
    fibra = df[df["eh_fibra"] == 1].groupby("mes")["acessos"].sum().rename("Fibra óptica")
    return pd.concat([total, fibra], axis=1).fillna(0).reset_index()


def participacao(df_mes: pd.DataFrame, coluna: str, topo: int = 10) -> pd.DataFrame:
    """Participação de cada valor de `coluna` no mês, com o resto agrupado em "Demais"."""
    s = df_mes.groupby(coluna)["acessos"].sum().sort_values(ascending=False)
    if len(s) > topo:
        s = pd.concat([s.head(topo), pd.Series({"Demais": s.iloc[topo:].sum()})])
    out = s.rename("acessos").rename_axis(coluna).reset_index()
    out["participacao"] = out["acessos"] / out["acessos"].sum()
    return out


def municipios(df_mes: pd.DataFrame) -> pd.DataFrame:
    """Ranking de municípios no mês: acessos, acessos por 100 habitantes, % fibra e velocidade."""
    df_mes = df_mes.assign(fibra=df_mes["acessos"].where(df_mes["eh_fibra"] == 1, 0))
    m = df_mes.groupby(["municipio", "populacao"], as_index=False)[
        ["acessos", "fibra", "acessos_x_mbps"]
    ].sum()
    m["por_100_hab"] = m["acessos"] / m["populacao"] * 100
    m["pct_fibra"] = m["fibra"] / m["acessos"]
    m["velocidade_media"] = m["acessos_x_mbps"] / m["acessos"]
    return m.drop(columns=["fibra", "acessos_x_mbps"]).sort_values("acessos", ascending=False)


def fibra_es_brasil(brasil: pd.DataFrame, df_es: pd.DataFrame) -> pd.DataFrame:
    """% de fibra por mês no ES (recorte filtrado) e no Brasil."""
    b = brasil.assign(mes=brasil["data_mes"].str[:7]).groupby("mes")[["acessos", "acessos_fibra"]].sum()
    es = evolucao(df_es).set_index("mes")
    return (
        pd.DataFrame(
            {
                "Brasil": b["acessos_fibra"] / b["acessos"],
                "Recorte do ES": es["Fibra óptica"] / es["Todos os acessos"],
            }
        )
        .dropna()
        .reset_index()
    )


def carregar_malha(pasta=AMOSTRA) -> list[dict]:
    """Contornos dos municípios do ES (IBGE), com os anéis no sentido horário que o Vega espera."""
    import json

    def area(anel):
        return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in itertools.pairwise(anel))

    def horario(anel, externo):
        return anel[::-1] if (area(anel) > 0) == externo else anel

    geo = json.loads((pasta / "malha_municipios_es.geojson").read_text(encoding="utf-8"))
    for f in geo["features"]:
        g = f["geometry"]
        poligonos = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for p in poligonos:
            p[:] = [horario(anel, i == 0) for i, anel in enumerate(p)]
    return geo["features"]


MESES_ABREV = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def rotulo(mes: str, ano_curto: bool = True) -> str:
    """'2026-10' -> 'out/26' (ou 'out/2026')."""
    ano = mes[2:4] if ano_curto else mes[:4]
    return f"{MESES_ABREV[int(mes[5:7]) - 1]}/{ano}"
