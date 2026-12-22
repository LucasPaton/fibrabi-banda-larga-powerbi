"""Cálculos do painel em Streamlit, separados da interface para poderem ser testados.

Os números são os mesmos das medidas DAX (powerbi/medidas.dax): acessos são um estoque,
então os indicadores usam sempre um mês, e nunca a soma de vários meses.
"""

import itertools
import re

import pandas as pd

from etl.config import AMOSTRA
from etl.modelo import tabelas


def carregar_tabela(pasta=AMOSTRA) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Monta o modelo a partir da amostra e devolve (fato com as dimensões, totais por UF)."""
    t = tabelas(pasta)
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


SUFIXO_EMPRESA = re.compile(r"[\s,.-]+(LTDA|S\.?\s?A|EIRELI|ME|EPP|SERVI[CÇ]OS|E|DE|EM)\.?$", re.IGNORECASE)


def nome_curto(nome: str, limite: int = 28) -> str:
    """Nome de empresa para exibição: tira razão social (LTDA, S.A., SERVICOS DE ...) e limita o tamanho."""
    n = re.split(r"\s+SERVI[CÇ]OS\s+(?:DE|EM)\s+", nome, maxsplit=1, flags=re.IGNORECASE)[0]
    n = re.sub(
        r"\bTELECOMUNICA[CÇ][OÕ]ES\b",
        lambda m: "TELECOM" if m[0].isupper() else "Telecom",
        n,
        flags=re.IGNORECASE,
    )
    while (sem := SUFIXO_EMPRESA.sub("", n)) != n and sem:
        n = sem
    return n if len(n) <= limite else n[: limite - 1].rstrip() + "…"


MESES_ABREV = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def rotulo(mes: str, ano_curto: bool = True) -> str:
    """'2026-10' -> 'out/26' (ou 'out/2026')."""
    ano = mes[2:4] if ano_curto else mes[:4]
    return f"{MESES_ABREV[int(mes[5:7]) - 1]}/{ano}"


# ---------------- análise: mês de referência, concentração e crescimento ----------------


def ultimo_mes_completo(df: pd.DataFrame) -> str:
    """Último mês em que informaram ao menos 95% das empresas do mês anterior (mesma regra de sql/00)."""
    n = df.groupby("mes")["cnpj"].nunique()
    incompleto = n < n.shift() * 0.95
    return n[~incompleto].index.max()


def hhi(df_mes: pd.DataFrame, por: str | None = None):
    """Índice Herfindahl-Hirschman (0 a 10.000) por empresa; com `por`, um HHI por valor da coluna."""
    if por is None:
        s = df_mes.groupby("empresa")["acessos"].sum()
        return float(((s / s.sum() * 100) ** 2).sum())
    s = df_mes.groupby([por, "empresa"])["acessos"].sum()
    return ((s / s.groupby(level=0).transform("sum") * 100) ** 2).groupby(level=0).sum()


def base_3m(df: pd.DataFrame, mes: str, por: str | None = None):
    """Mediana dos acessos nos 3 meses até `mes` (por valor de `por`, se dado).

    A mediana amortece meses em que uma empresa deixou de informar: a série da Anatel tem quedas
    pontuais de até 9% (por exemplo set/2025) que se desfazem no mês seguinte. Meses sem envio de
    uma empresa ficam de fora da mediana dela.
    """
    janela = [mes_anterior(mes, i) for i in range(3)]
    g = df[df["mes"].isin(janela)].groupby(([por] if por else []) + ["mes"])["acessos"].sum()
    return g.groupby(level=0).median() if por else g.median()


def crescimento_12m(df: pd.DataFrame, mes: str, por: str | None = None):
    """Variação em 12 meses de `base_3m` (mesma regra de sql/07)."""
    return base_3m(df, mes, por) / base_3m(df, mes_anterior(mes, 12), por) - 1


# ---------------- onde expandir: índice de oportunidade por município ----------------

# Pesos do índice (somam 1). Único lugar para ajustar; a metodologia está no README.
PESOS_OPORTUNIDADE = {
    "fibra_baixa": 0.25,  # pouca fibra: base ainda migrando de cabo, rádio ou xDSL
    "penetracao_baixa": 0.30,  # poucos acessos por 100 habitantes: demanda não atendida
    "concorrencia": 0.20,  # HHI baixo: mercado sem dono, mais fácil de entrar
    "crescimento": 0.25,  # base crescendo nos últimos 12 meses: demanda aquecida
}


def normalizar(s: pd.Series) -> pd.Series:
    """Nota de 0 a 100 pela posição (percentil): o menor valor vale 0 e o maior 100.

    Usa posição em vez de mínimo-máximo para que um município atípico não comprima os demais.
    Valores ausentes ficam com 0 (sem evidência, sem pontos).
    """
    r = s.rank(method="average")
    n = r.count()
    return ((r - 1) / (n - 1) * 100 if n > 1 else r * 0 + 100).fillna(0)


def indice_oportunidade(df: pd.DataFrame, mes: str, pesos: dict = PESOS_OPORTUNIDADE) -> pd.DataFrame:
    """Índice exploratório (0 a 100) de onde um provedor de fibra teria mais espaço para crescer."""
    df_mes = df[df["mes"] == mes]
    m = municipios(df_mes).set_index("municipio")
    m["hhi"] = hhi(df_mes, "municipio")
    m["crescimento_12m"] = crescimento_12m(df, mes, "municipio")
    notas = pd.DataFrame(
        {
            "fibra_baixa": normalizar(-m["pct_fibra"]),
            "penetracao_baixa": normalizar(-m["por_100_hab"]),
            "concorrencia": normalizar(-m["hhi"]),
            "crescimento": normalizar(m["crescimento_12m"]),
        }
    )
    m = m.join(notas.add_prefix("nota_"))
    m["indice"] = sum(notas[k] * p for k, p in pesos.items()) / sum(pesos.values())
    m = m.sort_values("indice", ascending=False).reset_index()
    m.insert(0, "posicao", range(1, len(m) + 1))
    return m


# ---------------- principais achados ----------------


def achados(df: pd.DataFrame, brasil: pd.DataFrame) -> list[dict]:
    """Achados de negócio com os números calculados no último mês completo do ES inteiro."""
    mes = ultimo_mes_completo(df)
    ano = mes_anterior(mes, 12)
    atual, antes = df[df["mes"] == mes], df[df["mes"] == ano]

    def fibra(t):
        return t.loc[t["eh_fibra"] == 1, "acessos"].sum() / t["acessos"].sum()

    br = brasil[brasil["data_mes"].str[:7] == mes]
    fibra_br = br["acessos_fibra"].sum() / br["acessos"].sum()

    porte, porte_antes = (base_3m(df, m, "porte") for m in (mes, ano))
    porte, porte_antes = porte / porte.sum(), porte_antes / porte_antes.sum()
    cresc_porte = crescimento_12m(df, mes, "porte")

    hhi_mun = hhi(atual, "municipio")
    s = atual.groupby(["municipio", "empresa"])["acessos"].sum()
    lider = (s / s.groupby(level=0).transform("sum")).groupby(level=0).max()

    pop = df.drop_duplicates("municipio").groupby("mesorregiao")["populacao"].sum()
    pen = (atual.groupby("mesorregiao")["acessos"].sum() / pop * 100).sort_values()

    vel, vel_antes = (t["acessos_x_mbps"].sum() / t["acessos"].sum() for t in (atual, antes))

    pouca_fibra = int((municipios(atual)["pct_fibra"] < 0.7).sum())
    ultimo = df["mes"].max()
    emp = df.groupby("mes")["cnpj"].nunique()

    def n(v):
        return f"{v:,.0f}".replace(",", ".")

    def p(v):
        return f"{v * 100:.1f}%".replace(".", ",")

    def pp(v):
        return f"{v * 100:+.1f}".replace(".", ",") + " p.p."

    r = rotulo(mes, False)
    return [
        {
            "titulo": "A fibra já é o padrão do mercado",
            "numero": p(fibra(atual)),
            "texto": f"dos acessos do ES em {r} são fibra óptica ({pp(fibra(atual) - fibra(antes))} em 12 meses), "
            f"acima da média do Brasil ({p(fibra_br)}).",
            "recomendacao": "Fibra deixou de ser diferencial: competir exige preço, atendimento e velocidade. "
            f"A migração restante (cabo, rádio, xDSL) está em poucos lugares: só {pouca_fibra} municípios "
            "têm menos de 70% de fibra.",
        },
        {
            "titulo": "Provedores pequenos crescem mais que as grandes operadoras",
            "numero": pp(porte["Pequeno Porte"] - porte_antes["Pequeno Porte"]),
            "texto": f"na participação dos provedores de pequeno porte em 12 meses (de {p(porte_antes['Pequeno Porte'])} "
            f"para {p(porte['Pequeno Porte'])}). A base deles cresceu {p(cresc_porte['Pequeno Porte'])}, contra "
            f"{p(cresc_porte['Grande Porte'])} das grandes.",
            "recomendacao": "O crescimento do ES vem dos regionais: para uma operadora grande, aquisição de "
            "provedores locais tende a render mais que disputa porta a porta.",
        },
        {
            "titulo": "O estado é competitivo, mas cada município tem dono",
            "numero": f"{int((hhi_mun > 2500).sum())} de {len(hhi_mun)}",
            "texto": f"municípios têm concentração alta (HHI acima de 2.500), embora o HHI do estado seja só "
            f"{n(hhi(atual))}. Em {int((lider > 0.5).sum())} deles a líder tem mais da metade dos acessos.",
            "recomendacao": "Analise a concorrência no nível do município, não do estado: a média estadual "
            "esconde mercados locais dominados por uma empresa.",
        },
        {
            "titulo": "A internet fixa chega menos ao interior",
            "numero": f"{pen.iloc[0]:.1f} x {pen.iloc[-1]:.1f}".replace(".", ","),
            "texto": f"acessos por 100 habitantes: {pen.index[0]} contra {pen.index[-1]} em {r}. "
            "Como a medida já é por habitante, o tamanho da população não explica a diferença.",
            "recomendacao": f"A região {pen.index[0]} é a candidata natural para expansão; o índice da aba "
            "Onde expandir aponta os municípios.",
        },
        {
            "titulo": "Os planos ficaram mais rápidos",
            "numero": f"{vel:.0f} Mbps",
            "texto": f"de velocidade média ponderada em {r}, contra {vel_antes:.0f} Mbps um ano antes "
            f"(+{p(vel / vel_antes - 1)}).",
            "recomendacao": "A média já passa de 500 Mbps: oferta abaixo disso tende a competir só por preço. "
            "Dimensione a rede (e os planos de entrada) para esse patamar.",
        },
        {
            "titulo": "O último mês publicado ainda está incompleto",
            "numero": f"{emp[ultimo]} x {emp[mes_anterior(ultimo)]}",
            "texto": f"empresas informantes em {rotulo(ultimo, False)} contra o mês anterior. A queda dos acessos "
            "no último mês é, em boa parte, falta de envio, e não perda de clientes.",
            "recomendacao": f"Use {r} como referência e trate o último mês como prévia. "
            "O painel e as consultas SQL já fazem isso.",
        },
    ]
