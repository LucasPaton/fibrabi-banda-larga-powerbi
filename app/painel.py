"""FibraBI em Streamlit: a mesma análise do painel do Power BI, em três páginas.

Rodar: streamlit run app/painel.py
"""

import sys
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # permite importar etl/ e app/

from app import calculos as c

AZUL, VERDE, CINZA = "#1F4E79", "#2A9D8F", "#8D99AE"

st.set_page_config(page_title="FibraBI: banda larga fixa no ES", page_icon="📶", layout="wide")


@st.cache_data
def dados():
    return c.carregar_tabela()


def numero(v: float) -> str:
    return f"{v:,.0f}".replace(",", ".")


def pct(v, sinal=False) -> str:
    if v is None:
        return "sem base"
    return (f"{v:+.1%}" if sinal else f"{v:.1%}").replace(".", ",")


def mes_extenso(mes: str) -> str:
    nomes = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    return f"{nomes[int(mes[5:]) - 1]}/{mes[:4]}"


df_todo, brasil = dados()
meses = sorted(df_todo["mes"].unique())

# ---------------- filtros ----------------
with st.sidebar:
    st.header("Filtros")
    mes = st.select_slider("Mês de referência", options=meses, value=meses[-1], format_func=mes_extenso)
    pessoas = sorted(df_todo["tipo_pessoa"].unique())
    pessoa = st.multiselect("Tipo de cliente", pessoas, default=pessoas)
    cidades = st.multiselect("Municípios", sorted(df_todo["municipio"].unique()), placeholder="Todo o ES")
    st.caption(
        "Fonte: Anatel (dados abertos de acessos de banda larga fixa) e IBGE (população). "
        "Acessos são um estoque: os indicadores usam o mês escolhido, nunca a soma de meses."
    )

df = df_todo[df_todo["tipo_pessoa"].isin(pessoa)]
if cidades:
    df = df[df["municipio"].isin(cidades)]
if df.empty:
    st.warning("Nenhum dado para os filtros escolhidos.")
    st.stop()

df_mes = df[df["mes"] == mes]
populacao = df_todo.drop_duplicates("municipio").set_index("municipio")["populacao"]
populacao = int(populacao[cidades].sum() if cidades else populacao.sum())
ind = c.indicadores(df, mes, populacao)

st.title("📶 FibraBI")
st.markdown(
    f"**Banda larga fixa no Espírito Santo** · {mes_extenso(mes)} · "
    f"{'todo o estado' if not cidades else ', '.join(cidades)}"
)
if ind["mes_incompleto"]:
    st.info(
        f"{mes_extenso(mes)} tem {ind['empresas']} empresas informantes, menos que o mês anterior. "
        "O mês pode estar incompleto, e a variação mensal tende a sair menor do que a real."
    )

visao, mercado, cidades_tab = st.tabs(["Visão geral", "Mercado e empresas", "Municípios e tecnologia"])

# ---------------- visão geral ----------------
with visao:
    k = st.columns(6)
    k[0].metric("Acessos", numero(ind["acessos"]))
    k[1].metric("Variação no mês", pct(ind["variacao_mes"], True))
    k[2].metric("Variação em 12 meses", pct(ind["variacao_ano"], True))
    k[3].metric("Fibra óptica", pct(ind["pct_fibra"]))
    k[4].metric("Velocidade média", f"{ind['velocidade_media']:.0f} Mbps")
    k[5].metric("Acessos por 100 hab.", f"{ind['por_100_hab']:.1f}".replace(".", ","))

    evo = c.evolucao(df).melt("mes", var_name="série", value_name="acessos")
    linha = (
        alt.Chart(evo)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X("mes:N", title=None, axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("acessos:Q", title="acessos", axis=alt.Axis(format="~s")),
            color=alt.Color(
                "série:N",
                scale=alt.Scale(range=[VERDE, AZUL]),
                legend=alt.Legend(orient="bottom", title=None),
            ),
            tooltip=["mes", "série", alt.Tooltip("acessos:Q", format=",.0f")],
        )
    )
    regra = alt.Chart(evo[evo["mes"] == mes]).mark_rule(color=CINZA, strokeDash=[4, 4]).encode(x="mes:N")
    st.subheader("Acessos por mês")
    st.altair_chart((linha + regra).properties(height=340), use_container_width=True)

    st.subheader("Participação da fibra: recorte do ES x Brasil")
    comp = c.fibra_es_brasil(brasil, df).melt("mes", var_name="série", value_name="fibra")
    st.altair_chart(
        alt.Chart(comp)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X("mes:N", title=None, axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("fibra:Q", title="% fibra", axis=alt.Axis(format="%"), scale=alt.Scale(zero=False)),
            color=alt.Color(
                "série:N",
                scale=alt.Scale(range=[CINZA, VERDE]),
                legend=alt.Legend(orient="bottom", title=None),
            ),
            tooltip=["mes", "série", alt.Tooltip("fibra:Q", format=".1%")],
        )
        .properties(height=260),
        use_container_width=True,
    )

# ---------------- mercado ----------------
with mercado:
    esq, dir_ = st.columns([3, 2])
    part = c.participacao(df_mes, "empresa")
    esq.subheader(f"Participação por empresa ({mes_extenso(mes)})")
    esq.altair_chart(
        alt.Chart(part)
        .mark_bar(color=AZUL)
        .encode(
            x=alt.X("participacao:Q", title="% dos acessos", axis=alt.Axis(format="%")),
            y=alt.Y("empresa:N", sort=None, title=None),
            color=alt.condition(alt.datum.empresa == "Demais", alt.value(CINZA), alt.value(AZUL)),
            tooltip=[
                "empresa",
                alt.Tooltip("acessos:Q", format=",.0f"),
                alt.Tooltip("participacao:Q", format=".1%"),
            ],
        )
        .properties(height=380),
        use_container_width=True,
    )
    dir_.subheader("Porte das prestadoras")
    porte = c.participacao(df_mes, "porte")
    dir_.altair_chart(
        alt.Chart(porte)
        .mark_arc(innerRadius=60)
        .encode(
            theta="acessos:Q",
            color=alt.Color(
                "porte:N", scale=alt.Scale(range=[AZUL, VERDE, CINZA]), legend=alt.Legend(orient="bottom")
            ),
            tooltip=["porte", alt.Tooltip("participacao:Q", format=".1%")],
        )
        .properties(height=300),
        use_container_width=True,
    )
    dir_.metric("Empresas informantes no mês", ind["empresas"])

    st.subheader("Evolução das 5 maiores empresas")
    top5 = part[part["empresa"] != "Demais"]["empresa"].head(5).tolist()
    evo5 = df[df["empresa"].isin(top5)].groupby(["mes", "empresa"], as_index=False)["acessos"].sum()
    st.altair_chart(
        alt.Chart(evo5)
        .mark_line(strokeWidth=2)
        .encode(
            x=alt.X("mes:N", title=None, axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("acessos:Q", title="acessos", axis=alt.Axis(format="~s")),
            color=alt.Color("empresa:N", legend=alt.Legend(orient="bottom", title=None)),
            tooltip=["mes", "empresa", alt.Tooltip("acessos:Q", format=",.0f")],
        )
        .properties(height=300),
        use_container_width=True,
    )

# ---------------- municípios e tecnologia ----------------
with cidades_tab:
    st.subheader(f"Municípios ({mes_extenso(mes)})")
    st.dataframe(
        c.municipios(df_mes),
        hide_index=True,
        use_container_width=True,
        height=360,
        column_config={
            "municipio": "Município",
            "populacao": st.column_config.NumberColumn("População", format="localized"),
            "acessos": st.column_config.NumberColumn("Acessos", format="localized"),
            "por_100_hab": st.column_config.NumberColumn("Acessos por 100 hab.", format="%.1f"),
            "pct_fibra": st.column_config.ProgressColumn(
                "% fibra", format="percent", min_value=0, max_value=1
            ),
            "velocidade_media": st.column_config.NumberColumn("Velocidade média (Mbps)", format="%.0f"),
        },
    )
    a, b = st.columns(2)
    tec = c.participacao(df_mes, "meio_acesso", topo=6)
    a.subheader("Meio de acesso")
    a.altair_chart(
        alt.Chart(tec)
        .mark_bar(color=VERDE)
        .encode(
            x=alt.X("participacao:Q", title="% dos acessos", axis=alt.Axis(format="%")),
            y=alt.Y("meio_acesso:N", sort=None, title=None),
            tooltip=["meio_acesso", alt.Tooltip("participacao:Q", format=".1%")],
        )
        .properties(height=260),
        use_container_width=True,
    )
    faixa = df_mes.groupby(["ordem", "faixa_velocidade"], as_index=False)["acessos"].sum()
    b.subheader("Faixa de velocidade")
    b.altair_chart(
        alt.Chart(faixa)
        .mark_bar(color=AZUL)
        .encode(
            x=alt.X(
                "faixa_velocidade:N",
                sort=alt.EncodingSortField("ordem"),
                title=None,
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y("acessos:Q", title="acessos", axis=alt.Axis(format="~s")),
            tooltip=["faixa_velocidade", alt.Tooltip("acessos:Q", format=",.0f")],
        )
        .properties(height=260),
        use_container_width=True,
    )
