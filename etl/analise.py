"""Calcula os indicadores principais e gera gráficos em docs/.

Serve para conferir os números do painel do Power BI: as medidas DAX devem bater
com o que é impresso aqui (mesmo recorte: ES, todos os perfis de cliente e produto).
Lê o modelo em dados/modelo/ (rode `python -m etl.modelo` antes).
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from etl.config import MODELO, RAIZ

DOCS = RAIZ / "docs"
AZUL, VERDE, CINZA = "#1F4E79", "#2A9D8F", "#8D99AE"


def carregar() -> pd.DataFrame:
    """Junta o fato com as dimensões em uma tabela única (só para análise)."""

    def ler(nome, **kw):
        return pd.read_csv(MODELO / f"{nome}.csv", **kw)

    fato = ler("fato_acessos", dtype={"cnpj": str, "codigo_ibge": str})
    return (
        fato.merge(ler("dim_municipio", dtype={"codigo_ibge": str}), on="codigo_ibge")
        .merge(ler("dim_empresa", dtype={"cnpj": str}), on="cnpj")
        .merge(ler("dim_tecnologia"), on="id_tecnologia")
        .merge(ler("dim_faixa_velocidade"), on="id_faixa")
    )


def indicadores(df: pd.DataFrame) -> dict:
    por_mes = df.groupby("data_mes")["acessos"].sum()
    atual = por_mes.index[-1]
    anterior = por_mes.index[-2]
    ano_anterior = f"{int(atual[:4]) - 1}{atual[4:]}"
    ult = df[df["data_mes"] == atual]
    total = ult["acessos"].sum()
    populacao_es = pd.read_csv(MODELO / "dim_municipio.csv")["populacao"].sum()
    por_empresa = ult.groupby("empresa")["acessos"].sum().sort_values(ascending=False)
    por_grupo = ult.groupby("grupo_economico")["acessos"].sum().sort_values(ascending=False)
    por_muni = ult.groupby("municipio")["acessos"].sum().sort_values(ascending=False)
    return {
        "mes_atual": atual,
        "total_acessos": int(total),
        "variacao_mes": total / por_mes[anterior] - 1,
        "variacao_ano": total / por_mes[ano_anterior] - 1,
        "pct_fibra": ult.loc[ult["eh_fibra"] == 1, "acessos"].sum() / total,
        "velocidade_media_mbps": ult["acessos_x_mbps"].sum() / total,
        "acessos_por_100_hab": total / populacao_es * 100,
        "empresas_informantes": int(ult["cnpj"].nunique()),
        "empresas_informantes_mes_anterior": int(df.loc[df["data_mes"] == anterior, "cnpj"].nunique()),
        "empresa_lider": (por_empresa.index[0], por_empresa.iloc[0] / total),
        "grupo_lider": (por_grupo.index[0], por_grupo.iloc[0] / total),
        "municipio_lider": (por_muni.index[0], int(por_muni.iloc[0])),
        "por_mes": por_mes,
        "por_empresa": por_empresa,
    }


def imprimir(ind: dict) -> None:
    print(f"Mês mais recente: {ind['mes_atual']}")
    print(f"1. Total de acessos (ES):       {ind['total_acessos']:,}".replace(",", "."))
    print(f"2. Variação mês a mês:          {ind['variacao_mes']:+.2%}")
    print(f"   Variação ano a ano:          {ind['variacao_ano']:+.2%}")
    print(f"3. % fibra óptica:              {ind['pct_fibra']:.2%}")
    print(f"4. Velocidade média ponderada:  {ind['velocidade_media_mbps']:.1f} Mbps")
    print(f"5. Acessos por 100 habitantes:  {ind['acessos_por_100_hab']:.1f}")
    print(f"   Maior empresa:               {ind['empresa_lider'][0]} ({ind['empresa_lider'][1]:.2%})")
    print(f"   Maior grupo econômico:       {ind['grupo_lider'][0]} ({ind['grupo_lider'][1]:.2%})")
    muni, qtd = ind["municipio_lider"]
    print(f"   Maior município:             {muni} ({qtd:,})".replace(",", "."))
    print(
        f"   Empresas informantes:        {ind['empresas_informantes']} "
        f"(mês anterior: {ind['empresas_informantes_mes_anterior']})"
    )
    if ind["empresas_informantes"] < ind["empresas_informantes_mes_anterior"]:
        print("   ATENÇÃO: o mês mais recente tem menos empresas informantes; ele pode estar incompleto.")


def estilo(ax, titulo: str) -> None:
    ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def graficos(df: pd.DataFrame, ind: dict) -> None:
    DOCS.mkdir(exist_ok=True)
    atual = ind["mes_atual"]

    # 1) evolução mensal, total e fibra
    fibra = df[df["eh_fibra"] == 1].groupby("data_mes")["acessos"].sum()
    datas = pd.to_datetime(ind["por_mes"].index)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(datas, ind["por_mes"].values / 1e6, color=AZUL, lw=2.2, label="Todos os acessos")
    ax.plot(datas, fibra.values / 1e6, color=VERDE, lw=2.2, label="Fibra óptica")
    ax.set_ylabel("milhões de acessos")
    ax.set_ylim(0)
    ax.legend(frameon=False, loc="lower right")
    estilo(ax, "Banda larga fixa no Espírito Santo: acessos por mês")
    fig.tight_layout()
    fig.savefig(DOCS / "grafico_evolucao.png", dpi=130)
    plt.close(fig)

    # 2) participação por empresa no mês mais recente
    g = ind["por_empresa"]
    topo = pd.concat([g.head(7), pd.Series({"Demais": g.iloc[7:].sum()})]) / g.sum() * 100
    fig, ax = plt.subplots(figsize=(9, 4.2))
    barras = ax.barh(topo.index[::-1], topo.values[::-1], color=[CINZA] + [AZUL] * 7)
    ax.bar_label(barras, fmt="%.1f%%", padding=3)
    ax.set_xlabel("% dos acessos")
    estilo(ax, f"Participação por empresa ({atual[:7]})")
    ax.grid(axis="x", alpha=0.25)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(DOCS / "grafico_participacao.png", dpi=130)
    plt.close(fig)

    # 3) top 10 municípios: acessos por 100 habitantes e % fibra
    ult = df[df["data_mes"] == atual]
    m = ult.groupby(["municipio", "populacao"]).apply(
        lambda t: pd.Series(
            {"acessos": t["acessos"].sum(), "fibra": t.loc[t["eh_fibra"] == 1, "acessos"].sum()}
        ),
        include_groups=False,
    )
    m = m.reset_index()
    m["pct_fibra"] = m["fibra"] / m["acessos"] * 100
    m = m.nlargest(10, "acessos").sort_values("acessos")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    barras = ax.barh(m["municipio"], m["acessos"] / 1e3, color=AZUL)
    ax.bar_label(barras, labels=[f"{p:.0f}% fibra" for p in m["pct_fibra"]], padding=3)
    ax.set_xlabel("mil acessos")
    ax.set_xlim(0, m["acessos"].max() / 1e3 * 1.18)
    estilo(ax, f"10 maiores municípios do ES em acessos ({atual[:7]})")
    ax.grid(axis="x", alpha=0.25)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(DOCS / "grafico_municipios.png", dpi=130)
    plt.close(fig)


def main() -> None:
    df = carregar()
    ind = indicadores(df)
    imprimir(ind)
    graficos(df, ind)


if __name__ == "__main__":
    main()
