"""FibraBI em Streamlit: a mesma análise do painel do Power BI, em três páginas.

Rodar: streamlit run app/painel.py
"""

import importlib
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # permite importar etl/ e app/

from app import calculos as c

# O Streamlit Cloud relê este arquivo a cada push, mas mantém módulos já importados em memória.
c = importlib.reload(c)

# Paleta do tema FibraBI (a mesma do banner): marinho, turquesa para fibra e um único destaque âmbar.
# Fundo claro para leitura dos dados; o turquesa escuro (#0F766E) é o que passa AA sobre branco.
MARINHO, AZUL, VERDE, TURQUESA, AMBAR = "#10263D", "#1E4D7B", "#0F766E", "#5EEAD4", "#D97706"
TEXTO, TEXTO_2, TEXTO_3, LINHA, FUNDO = "#0F172A", "#475569", "#64748B", "#E2E8F0", "#F4F6FA"
CATEGORIAS = [AZUL, VERDE, AMBAR, "#6B93BA", "#94A3B8", "#14B8A6"]
# Escalas dos mapas, do claro ao escuro, só com as cores do tema.
ESCALA_FIBRA = ["#CCFBF1", "#5EEAD4", "#14B8A6", "#0F766E"]
ESCALA_MARINHO = ["#E0E9F2", "#93B1CE", "#1E4D7B", "#10263D"]
ESCALA_AMBAR = ["#FEF3C7", "#FBBF24", "#D97706", "#92400E"]
# Fibras ondulando no fundo do cabeçalho, como no banner do README.
_ONDAS = "".join(
    f'<path d="M0 {y} C 180 {y - 60}, 340 {y + 80}, 600 {y + 10}" fill="none" stroke="%235EEAD4" '
    f'stroke-opacity="{op}" stroke-width="2"/>'
    for y, op in zip(range(20, 320, 34), [0.2, 0.32, 0.45, 0.2, 0.32, 0.45, 0.2, 0.32, 0.45], strict=True)
)
FUNDO_HERO = f'url(\'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300" preserveAspectRatio="none">{_ONDAS}</svg>\')'

st.set_page_config(page_title="FibraBI · banda larga fixa no ES", page_icon="📶", layout="wide")

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp *:not([data-testid="stIconMaterial"]) {{ font-family: 'Inter', sans-serif; }}
.stApp {{ background: {FUNDO}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stStatusWidget"] {{ visibility: hidden; }}
.block-container {{ padding: 24px 32px 48px; max-width: 1320px; }}
section[data-testid="stSidebar"] {{ background: #FFFFFF; border-right: 1px solid {LINHA}; }}

.hero {{ background: linear-gradient(90deg, {MARINHO} 45%, rgba(16,38,61,0) 85%), {FUNDO_HERO} right / 60% 100% no-repeat,
         {MARINHO}; border-radius: 16px; padding: 32px; color: #F1F5F9; margin-bottom: 24px;
         box-shadow: 0 10px 15px rgba(16,38,61,.15); }}
.hero .marca {{ font-size: 12px; font-weight: 600; letter-spacing: .12em; text-transform: uppercase;
                color: {TURQUESA}; }}
.hero h1 {{ font-size: 32px; line-height: 1.15; font-weight: 700; margin: 8px 0; color: #F1F5F9; padding: 0; }}
.hero p {{ font-size: 16px; line-height: 1.6; color: #9DB2C7; margin: 0; max-width: 680px; }}
.pilulas {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 16px; }}
.pilula {{ background: {MARINHO}; border: 1px solid rgba(94,234,212,.45); border-radius: 999px;
           padding: 4px 12px; font-size: 12px; color: #F1F5F9; }}
.pilula b {{ color: {TURQUESA}; font-weight: 600; }}

.aviso {{ background: #FFFBEB; border: 1px solid #FDE68A; color: #92400E; border-radius: 12px;
          padding: 12px 16px; font-size: 14px; margin-bottom: 24px; }}

.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px;
         margin-bottom: 24px; }}
@media (min-width: 1100px) {{ .kpis {{ grid-template-columns: 1.5fr repeat(4, 1fr); }} }}
.kpi .rodape span {{ white-space: nowrap; }}
.kpi {{ background: #FFFFFF; border: 1px solid {LINHA}; border-radius: 12px; padding: 16px 16px 12px;
        box-shadow: 0 1px 2px rgba(15,23,42,.05); }}
.kpi .rotulo {{ font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase;
                color: {TEXTO_3}; }}
.valor {{ font-size: 30px; line-height: 1.2; font-weight: 700; color: {TEXTO}; margin: 8px 0 4px; }}
.valor small {{ font-size: 16px; font-weight: 500; color: {TEXTO_2}; }}
.kpi .rodape {{ display: flex; align-items: center; justify-content: space-between; gap: 8px;
                font-size: 12px; color: {TEXTO_2}; min-height: 28px; }}
.chip {{ border-radius: 999px; padding: 2px 8px; font-weight: 600; font-size: 12px; }}
.sobe {{ background: #DCFCE7; color: #15803D; }}
.desce {{ background: #FEE2E2; color: #B91C1C; }}
.neutro {{ background: #F1F5F9; color: {TEXTO_2}; }}

[class*="st-key-card"] {{ background: #FFFFFF; border: 1px solid {LINHA}; border-radius: 12px;
                          padding: 24px; box-shadow: 0 1px 2px rgba(15,23,42,.05); }}
.titulo {{ font-size: 18px; font-weight: 600; color: {TEXTO}; margin: 0; line-height: 1.25; }}
.subtitulo {{ font-size: 14px; color: {TEXTO_2}; margin: 4px 0 8px; }}

[role="tablist"] {{ gap: 8px; margin-bottom: 16px; border: none; box-shadow: none; }}
[role="tablist"]::before, [role="tablist"]::after, .react-aria-SelectionIndicator {{ display: none; }}
[data-testid="stTab"] {{ background: #FFFFFF; border: 1px solid {LINHA}; border-radius: 999px;
                         padding: 8px 16px !important; }}
[data-testid="stTab"] p {{ font-size: 14px; font-weight: 500; color: {TEXTO_2}; }}
[data-testid="stTab"][aria-selected="true"] {{ background: {MARINHO}; border-color: {MARINHO}; }}
[data-testid="stTab"][aria-selected="true"] p {{ color: #FFFFFF; }}

.lateral-marca {{ font-size: 20px; font-weight: 700; color: {MARINHO}; }}
.lateral-marca span {{ color: {VERDE}; }}
.lateral-texto {{ font-size: 12px; line-height: 1.5; color: {TEXTO_2}; }}
.achado-acao {{ font-size: 14px; line-height: 1.5; color: {TEXTO}; background: #F0FDFA;
                border-left: 3px solid {VERDE}; border-radius: 0 8px 8px 0; padding: 8px 12px; margin: 0; }}
.rodape-pagina {{ font-size: 12px; color: {TEXTO_2}; margin-top: 32px; }}
.rodape-pagina a {{ color: {VERDE}; }}
</style>
""",
    unsafe_allow_html=True,
)


@alt.theme.register("fibrabi", enable=True)
def tema():
    eixo = {
        "labelColor": TEXTO_2,
        "labelFontSize": 12,
        "titleColor": TEXTO_2,
        "titleFontSize": 12,
        "titleFontWeight": 500,
        "gridColor": "#EEF2F6",
        "domain": False,
        "ticks": False,
        "labelPadding": 8,
    }
    return alt.theme.ThemeConfig(
        {
            "config": {
                "font": "Inter",
                "background": "transparent",
                "view": {"stroke": None},
                "axis": eixo,
                "legend": {
                    "labelColor": TEXTO_2,
                    "labelFontSize": 12,
                    "symbolType": "circle",
                    "columnPadding": 24,
                },
                "range": {"category": CATEGORIAS},
            }
        }
    )


def grafico(chart, altura):
    if chart.padding is alt.Undefined:
        chart = chart.properties(padding={"left": 16, "right": 24, "top": 8, "bottom": 4})
    st.altair_chart(chart.properties(height=altura), width="stretch", theme=None)


def cabecalho(titulo, subtitulo=""):
    sub = f'<p class="subtitulo">{subtitulo}</p>' if subtitulo else ""
    st.markdown(f'<p class="titulo">{titulo}</p>{sub}', unsafe_allow_html=True)


def numero(v: float) -> str:
    return f"{v:,.0f}".replace(",", ".")


def pct(v, casas=1) -> str:
    return f"{v * 100:.{casas}f}%".replace(".", ",")


def chip(v, sufixo):
    if v is None:
        return '<span class="chip neutro">sem base</span>'
    classe = "sobe" if v > 0 else "desce" if v < 0 else "neutro"
    seta = "▲" if v > 0 else "▼" if v < 0 else "•"
    return f'<span class="chip {classe}">{seta} {pct(abs(v))}</span> {sufixo}'


def minigrafico(valores, cor=AZUL) -> str:
    """Linha pequena em SVG com os últimos meses."""
    v = list(valores)
    if len(v) < 2:
        return ""
    menor, maior = min(v), max(v)
    faixa = (maior - menor) or 1
    pontos = " ".join(
        f"{i * 72 / (len(v) - 1):.1f},{24 - (x - menor) / faixa * 20:.1f}" for i, x in enumerate(v)
    )
    return (
        f'<svg width="72" height="28" viewBox="0 0 72 28"><polyline points="{pontos}" fill="none" '
        f'stroke="{cor}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    )


def cartao(rotulo, valor, rodape, mini=""):
    return (
        f'<div class="kpi"><div class="rotulo">{rotulo}</div><div class="valor">{valor}</div>'
        f'<div class="rodape"><span>{rodape}</span>{mini}</div></div>'
    )


def eixo_meses(meses):
    """Eixo x com rótulo a cada 3 meses (jan/24, abr/24...)."""
    rotulos = [c.rotulo(m) for m in meses]
    return alt.X(
        "rotulo:N", sort=rotulos, title=None, axis=alt.Axis(values=rotulos[::3], labelAngle=0, grid=False)
    )


def barras_rotuladas(tabela, campo_y, cor, altura, ordem=None):
    """Barras horizontais com o percentual escrito ao lado, sem eixo x."""
    tabela = tabela.assign(texto=tabela["participacao"].map(pct))
    y = alt.Y(f"{campo_y}:N", sort=ordem, title=None, axis=alt.Axis(grid=False, labelLimit=240))
    base = alt.Chart(tabela).encode(
        y=y,
        x=alt.X("participacao:Q", axis=None, scale=alt.Scale(domainMax=1.15 * tabela["participacao"].max())),
    )
    cor_enc = cor if isinstance(cor, alt.Color) else alt.value(cor)
    barras = base.mark_bar(cornerRadiusEnd=4, height=16).encode(
        color=cor_enc,
        tooltip=[
            alt.Tooltip(f"{campo_y}:N", title=" "),
            alt.Tooltip("acessos:Q", format=",.0f"),
            alt.Tooltip("participacao:Q", format=".1%"),
        ],
    )
    grafico(
        barras + base.mark_text(align="left", dx=6, fontSize=12, color=TEXTO_2).encode(text="texto:N"), altura
    )


def rosca(tabela, campo, cores, altura):
    grafico(
        alt.Chart(tabela)
        .mark_arc(innerRadius=64, cornerRadius=4, padAngle=0.02)
        .encode(
            theta="acessos:Q",
            color=alt.Color(
                f"{campo}:N", scale=alt.Scale(range=cores), legend=alt.Legend(orient="bottom", title=None)
            ),
            tooltip=[
                alt.Tooltip(f"{campo}:N", title=" "),
                alt.Tooltip("participacao:Q", format=".1%"),
                alt.Tooltip("acessos:Q", format=",.0f"),
            ],
        ),
        altura,
    )


def mapa_municipios(tabela, campo, fmt, escala, tooltip, altura=470):
    """Mapa coroplético dos municípios; `tabela` precisa de codigo_ibge e das colunas do tooltip."""
    colunas = [t.shorthand.split(":")[0] for t in tooltip]
    grafico(
        alt.Chart(alt.Data(values=malha))
        .mark_geoshape(stroke="#FFFFFF", strokeWidth=0.6)
        .transform_lookup(lookup="properties.codarea", from_=alt.LookupData(tabela, "codigo_ibge", colunas))
        .encode(
            color=alt.Color(
                f"{campo}:Q",
                scale=alt.Scale(range=escala),
                legend=alt.Legend(orient="bottom", title=None, format=fmt, gradientLength=240),
            ),
            tooltip=tooltip,
        )
        .project("mercator", center=[-40.65, -19.62], scale=6400),
        altura,
    )


@st.cache_data
def analise():
    """Achados e índice de oportunidade do ES inteiro no último mês completo."""
    df, brasil, _ = dados()
    mes_ref = c.ultimo_mes_completo(df)
    return mes_ref, c.achados(df, brasil), c.indice_oportunidade(df, mes_ref)


@st.cache_data
def dados():
    df, brasil = c.carregar_tabela()
    return df, brasil, c.carregar_malha()


df_todo, brasil, malha = dados()
meses = sorted(df_todo["mes"].unique())

# ---------------- barra lateral ----------------
with st.sidebar:
    st.markdown('<div class="lateral-marca">Fibra<span>BI</span></div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="lateral-texto">Acessos de banda larga fixa no Espírito Santo, com dados abertos da Anatel.</p>',
        unsafe_allow_html=True,
    )
    st.divider()
    mes = st.select_slider(
        "Mês de referência", options=meses, value=meses[-1], format_func=lambda m: c.rotulo(m, False)
    )
    pessoas = sorted(df_todo["tipo_pessoa"].unique())
    pessoa = st.pills("Tipo de cliente", pessoas, selection_mode="multi", default=pessoas)
    cidades = st.multiselect("Municípios", sorted(df_todo["municipio"].unique()), placeholder="Todo o ES")
    st.divider()
    st.markdown(
        '<p class="lateral-texto"><b>Como ler:</b> acessos são um estoque (quantos contratos existem no mês), '
        "então os indicadores usam o mês escolhido e nunca somam meses.</p>"
        '<p class="lateral-texto"><b>Fontes:</b> Anatel (acessos de banda larga fixa) e IBGE '
        "(população e malha dos municípios).</p>",
        unsafe_allow_html=True,
    )

df = df_todo[df_todo["tipo_pessoa"].isin(pessoa or pessoas)]
if cidades:
    df = df[df["municipio"].isin(cidades)]
if df.empty:
    st.warning("Nenhum dado para os filtros escolhidos.")
    st.stop()

df_mes = df[df["mes"] == mes]
pop_mun = df_todo.drop_duplicates("municipio").set_index("municipio")["populacao"]
populacao = int(pop_mun[cidades].sum() if cidades else pop_mun.sum())
ind = c.indicadores(df, mes, populacao)
recorte = "Todo o Espírito Santo" if not cidades else ", ".join(cidades)

# ---------------- cabeçalho ----------------
st.markdown(
    f"""
<div class="hero">
  <div class="marca">FibraBI · painel de dados abertos</div>
  <h1>Banda larga fixa no Espírito Santo</h1>
  <p>Quantos acessos existem, quem domina o mercado, quanto já é fibra óptica e onde a internet fixa
     chega mais, município por município.</p>
  <div class="pilulas">
    <span class="pilula"><b>Mês</b> {c.rotulo(mes, False)}</span>
    <span class="pilula"><b>Recorte</b> {recorte}</span>
    <span class="pilula"><b>{ind["empresas"]}</b> empresas informantes</span>
    <span class="pilula"><b>Fonte</b> Anatel · IBGE</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)
if ind["mes_incompleto"]:
    st.markdown(
        f'<div class="aviso"><b>Mês possivelmente incompleto.</b> {c.rotulo(mes, False)} tem {ind["empresas"]} '
        "empresas informantes, menos que o mês anterior, então a variação mensal tende a sair menor que a real.</div>",
        unsafe_allow_html=True,
    )

serie = c.evolucao(df).set_index("mes")
ate = serie.loc[:mes].tail(12)
fibra_pct = ate["Fibra óptica"] / ate["Todos os acessos"]
var_ano = (
    "–"
    if ind["variacao_ano"] is None
    else ("+" if ind["variacao_ano"] > 0 else "") + pct(ind["variacao_ano"])
)
st.markdown(
    '<div class="kpis">'
    + cartao(
        "Acessos",
        numero(ind["acessos"]),
        chip(ind["variacao_mes"], "no mês"),
        minigrafico(ate["Todos os acessos"]),
    )
    + cartao("Em 12 meses", var_ano, f"vs. {c.rotulo(c.mes_anterior(mes, 12), False)}")
    + cartao("Fibra óptica", pct(ind["pct_fibra"]), "dos acessos", minigrafico(fibra_pct, VERDE))
    + cartao(
        "Velocidade média", f"{ind['velocidade_media']:.0f} <small>Mbps</small>", "ponderada pelos acessos"
    )
    + cartao("Por 100 habitantes", f"{ind['por_100_hab']:.1f}".replace(".", ","), "acessos fixos")
    + "</div>",
    unsafe_allow_html=True,
)

ABAS = {
    "geral": "Visão geral",
    "mercado": "Mercado e empresas",
    "mapa": "Municípios e tecnologia",
    "achados": "Principais achados",
    "expandir": "Onde expandir",
}
aba_inicial = ABAS.get(st.query_params.get("aba", ""), "Visão geral")  # ex.: ?aba=mapa abre direto o mapa
visao, mercado, territorio, aba_achados, aba_expandir = st.tabs(list(ABAS.values()), default=aba_inicial)

# ---------------- visão geral ----------------
with visao:
    with st.container(key="card_evolucao"):
        cabecalho(
            "Acessos por mês",
            "Total de acessos e quanto deles é fibra óptica. A linha tracejada marca o mês escolhido.",
        )
        evo = c.evolucao(df)
        evo["rotulo"] = evo["mes"].map(c.rotulo)
        x = eixo_meses(evo["mes"])
        base = alt.Chart(evo).encode(x=x)
        gradiente = alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(30,77,123,0.25)", offset=0),
                alt.GradientStop(color="rgba(30,77,123,0)", offset=1),
            ],
            x1=1,
            x2=1,
            y1=0,
            y2=1,
        )
        area = base.mark_area(line={"color": AZUL, "strokeWidth": 2}, color=gradiente).encode(
            y=alt.Y("Todos os acessos:Q", title=None, axis=alt.Axis(format="~s", tickCount=5))
        )
        linha = base.mark_line(color=VERDE, strokeWidth=2.5).encode(y="Fibra óptica:Q")
        passar = alt.selection_point(on="pointerover", nearest=True, fields=["rotulo"], empty=False)
        guia = (
            base.mark_rule(color=TEXTO_3, strokeWidth=8)
            .encode(
                opacity=alt.condition(passar, alt.value(0.25), alt.value(0)),
                tooltip=[
                    alt.Tooltip("rotulo:N", title="Mês"),
                    alt.Tooltip("Todos os acessos:Q", format=",.0f"),
                    alt.Tooltip("Fibra óptica:Q", format=",.0f"),
                ],
            )
            .add_params(passar)
        )
        marca = (
            alt.Chart(pd.DataFrame({"rotulo": [c.rotulo(mes)]}))
            .mark_rule(color=AMBAR, strokeDash=[4, 4], strokeWidth=1.5)
            .encode(x=x)
        )
        grafico(area + linha + guia + marca, 320)
        st.markdown(
            f'<span style="color:{AZUL};font-size:12px">● Todos os acessos</span>&nbsp;&nbsp;&nbsp;'
            f'<span style="color:{VERDE};font-size:12px">● Fibra óptica</span>',
            unsafe_allow_html=True,
        )

    esq, dir_ = st.columns([3, 2], gap="medium")
    with esq, st.container(key="card_brasil"):
        cabecalho("Fibra: recorte x Brasil", "Participação da fibra óptica no total de acessos.")
        comp = c.fibra_es_brasil(brasil, df)
        comp["rotulo"] = comp["mes"].map(c.rotulo)
        longo = comp.melt(["mes", "rotulo"], var_name="série", value_name="fibra")
        grafico(
            alt.Chart(longo)
            .mark_line(strokeWidth=2.5)
            .encode(
                x=eixo_meses(comp["mes"]),
                y=alt.Y(
                    "fibra:Q",
                    title=None,
                    axis=alt.Axis(format=".0%", tickCount=4),
                    scale=alt.Scale(zero=False),
                ),
                color=alt.Color(
                    "série:N",
                    scale=alt.Scale(domain=["Recorte do ES", "Brasil"], range=[VERDE, TEXTO_3]),
                    legend=alt.Legend(orient="top", title=None),
                ),
                tooltip=[
                    alt.Tooltip("rotulo:N", title="Mês"),
                    "série:N",
                    alt.Tooltip("fibra:Q", format=".1%"),
                ],
            ),
            240,
        )
    with dir_, st.container(key="card_tipo"):
        cabecalho("Quem contrata", f"Acessos por tipo de cliente em {c.rotulo(mes, False)}.")
        rosca(c.participacao(df_mes, "tipo_pessoa"), "tipo_pessoa", [AZUL, TURQUESA], 240)

# ---------------- mercado ----------------
with mercado:
    part = c.participacao(df_mes, "empresa")
    part["empresa"] = part["empresa"].map(c.nome_curto)
    lider = part.iloc[0]
    esq, dir_ = st.columns([3, 2], gap="medium")
    with esq, st.container(key="card_empresas"):
        cabecalho(
            "Participação por empresa",
            f"As 10 maiores em {c.rotulo(mes, False)}. {lider['empresa']} lidera com {pct(lider['participacao'])}.",
        )
        part["destaque"] = part["empresa"].map(
            lambda e: "Demais" if e == "Demais" else ("Líder" if e == lider["empresa"] else "Outras")
        )
        cor = alt.Color(
            "destaque:N",
            scale=alt.Scale(domain=["Líder", "Outras", "Demais"], range=[MARINHO, "#6B93BA", "#CBD5E1"]),
            legend=None,
        )
        barras_rotuladas(part, "empresa", cor, 380)
    with dir_:
        with st.container(key="card_porte"):
            cabecalho("Porte das prestadoras", "Grandes operadoras x provedores de pequeno porte.")
            rosca(c.participacao(df_mes, "porte"), "porte", [MARINHO, TURQUESA], 220)
        with st.container(key="card_concentracao"):
            hhi = int(c.hhi(df_mes))
            nivel = "baixa" if hhi < 1500 else "moderada" if hhi < 2500 else "alta"
            cabecalho("Concentração do mercado", "Índice Herfindahl-Hirschman (HHI), de 0 a 10.000.")
            st.markdown(
                f'<div class="valor">{numero(hhi)}</div>'
                f'<p class="subtitulo">Concentração <b>{nivel}</b>: abaixo de 1.500 o mercado é considerado competitivo.</p>',
                unsafe_allow_html=True,
            )

    with st.container(key="card_top5"):
        cabecalho("Evolução das 5 maiores", "Acessos por mês das cinco empresas líderes no mês escolhido.")
        top5 = part[part["empresa"] != "Demais"]["empresa"].head(5).tolist()
        evo5 = df[df["empresa"].isin(top5)].groupby(["mes", "empresa"], as_index=False)["acessos"].sum()
        evo5["rotulo"] = evo5["mes"].map(c.rotulo)
        ultimo = evo5[evo5["mes"] == evo5["mes"].max()]
        cores = alt.Color("empresa:N", sort=top5, scale=alt.Scale(range=CATEGORIAS), legend=None)
        x5 = eixo_meses(sorted(evo5["mes"].unique()))
        linhas5 = (
            alt.Chart(evo5)
            .mark_line(strokeWidth=2.5)
            .encode(
                x=x5,
                y=alt.Y("acessos:Q", title=None, axis=alt.Axis(format="~s", tickCount=5)),
                color=cores,
                tooltip=[
                    alt.Tooltip("rotulo:N", title="Mês"),
                    "empresa",
                    alt.Tooltip("acessos:Q", format=",.0f"),
                ],
            )
        )
        nomes = (
            alt.Chart(ultimo)
            .mark_text(align="left", dx=8, fontSize=12, fontWeight=600)
            .encode(x=x5, y="acessos:Q", text="empresa:N", color=cores)
        )
        grafico((linhas5 + nomes).properties(padding={"left": 16, "right": 150, "top": 8, "bottom": 4}), 300)

# ---------------- municípios e tecnologia ----------------
with territorio:
    ranking = c.municipios(df_mes)
    metricas = {
        "% fibra": ("pct_fibra", ".0%", ESCALA_FIBRA),
        "Acessos por 100 hab.": ("por_100_hab", ".0f", ESCALA_MARINHO),
        "Velocidade média": ("velocidade_media", ".0f", ESCALA_MARINHO),
    }
    esq, dir_ = st.columns([3, 2], gap="medium")
    with esq, st.container(key="card_mapa"):
        cabecalho(
            "Mapa dos municípios",
            f"{c.rotulo(mes, False)} · passe o mouse sobre um município para ver os números.",
        )
        escolha = st.segmented_control(
            "Cor do mapa", list(metricas), default="% fibra", label_visibility="collapsed"
        )
        campo, fmt, escala = metricas[escolha or "% fibra"]
        tabela_mapa = ranking.merge(df_todo[["municipio", "codigo_ibge"]].drop_duplicates(), on="municipio")
        mapa_municipios(
            tabela_mapa,
            campo,
            fmt,
            escala,
            [
                alt.Tooltip("municipio:N", title="Município"),
                alt.Tooltip("acessos:Q", title="Acessos", format=",.0f"),
                alt.Tooltip("pct_fibra:Q", title="% fibra", format=".1%"),
                alt.Tooltip("por_100_hab:Q", title="Por 100 hab.", format=".1f"),
                alt.Tooltip("velocidade_media:Q", title="Velocidade (Mbps)", format=".0f"),
            ],
        )
    with dir_:
        with st.container(key="card_meio"):
            cabecalho("Meio de acesso", "Tecnologia física que leva a internet até o cliente.")
            barras_rotuladas(c.participacao(df_mes, "meio_acesso", topo=6), "meio_acesso", VERDE, 190)
        with st.container(key="card_faixa"):
            cabecalho("Faixa de velocidade", "Faixas oficiais da Anatel: quase tudo já passa de 34 Mbps.")
            faixa = df_mes.groupby(["ordem", "faixa_velocidade"], as_index=False)["acessos"].sum()
            faixa["participacao"] = faixa["acessos"] / faixa["acessos"].sum()
            ordem = faixa.sort_values("ordem", ascending=False)["faixa_velocidade"].tolist()
            barras_rotuladas(faixa, "faixa_velocidade", AZUL, 190, ordem)

    with st.container(key="card_tabela"):
        cabecalho("Ranking dos municípios", "Clique no cabeçalho de uma coluna para ordenar.")
        st.dataframe(
            ranking.assign(por_100_hab=ranking["por_100_hab"].round(1)),
            hide_index=True,
            width="stretch",
            height=420,
            column_config={
                "municipio": st.column_config.TextColumn("Município", width="medium"),
                "populacao": st.column_config.NumberColumn("População", format="localized"),
                "acessos": st.column_config.NumberColumn("Acessos", format="localized"),
                "por_100_hab": st.column_config.NumberColumn("Por 100 hab.", format="localized"),
                "pct_fibra": st.column_config.ProgressColumn(
                    "% fibra", format="percent", min_value=0, max_value=1
                ),
                "velocidade_media": st.column_config.NumberColumn("Velocidade (Mbps)", format="%.0f"),
            },
        )

mes_ref, lista_achados, indice = analise()
codigos = df_todo[["municipio", "codigo_ibge"]].drop_duplicates()

# ---------------- principais achados ----------------
with aba_achados:
    st.markdown(
        f'<p class="subtitulo">Números calculados agora, sobre todo o ES em <b>{c.rotulo(mes_ref, False)}</b> '
        "(último mês com dados completos), com dados abertos da Anatel e do IBGE. Os filtros da barra lateral "
        "não se aplicam a esta aba.</p>",
        unsafe_allow_html=True,
    )
    for linha in range(0, len(lista_achados), 2):
        for coluna, a in zip(st.columns(2, gap="medium"), lista_achados[linha : linha + 2], strict=False):
            with coluna, st.container(key=f"card_achado_{linha}_{a['titulo'][:12]}"):
                st.markdown(
                    f'<p class="titulo">{a["titulo"]}</p>'
                    f'<div class="valor">{a["numero"]}</div>'
                    f'<p class="subtitulo">{a["texto"]}</p>'
                    f'<p class="achado-acao"><b>O que fazer:</b> {a["recomendacao"]}</p>',
                    unsafe_allow_html=True,
                )

# ---------------- onde expandir ----------------
with aba_expandir:
    pesos = " · ".join(
        f"{nome} {int(c.PESOS_OPORTUNIDADE[chave] * 100)}%"
        for chave, nome in [
            ("penetracao_baixa", "poucos acessos por habitante"),
            ("fibra_baixa", "pouca fibra"),
            ("crescimento", "crescimento em 12 meses"),
            ("concorrencia", "mercado pouco concentrado"),
        ]
    )
    st.markdown(
        '<div class="aviso"><b>Indicador exploratório, não é recomendação de investimento.</b> '
        "Combina só dados públicos da Anatel e a população do IBGE; não considera custo de rede, renda, "
        "relevo nem planos das concorrentes.</div>",
        unsafe_allow_html=True,
    )
    esq, dir_ = st.columns([5, 7], gap="medium")
    with esq, st.container(key="card_mapa_indice"):
        cabecalho(
            "Índice de oportunidade por município",
            f"0 a 100, {c.rotulo(mes_ref, False)}. Pesos: {pesos}. Cada critério vira nota de 0 a 100 "
            "pela posição do município entre os 78.",
        )
        mapa_municipios(
            indice.merge(codigos, on="municipio"),
            "indice",
            ".0f",
            ESCALA_AMBAR,
            [
                alt.Tooltip("municipio:N", title="Município"),
                alt.Tooltip("posicao:Q", title="Posição"),
                alt.Tooltip("indice:Q", title="Índice", format=".0f"),
                alt.Tooltip("pct_fibra:Q", title="% fibra", format=".1%"),
                alt.Tooltip("por_100_hab:Q", title="Por 100 hab.", format=".1f"),
                alt.Tooltip("hhi:Q", title="HHI", format=",.0f"),
                alt.Tooltip("crescimento_12m:Q", title="Crescimento 12 meses", format="+.1%"),
            ],
        )
    with dir_, st.container(key="card_top_indice"):
        cabecalho("Top 20", "Ordenado pelo índice. Clique no cabeçalho para reordenar.")
        top20 = indice.head(20)[
            ["posicao", "municipio", "indice", "pct_fibra", "por_100_hab", "hhi", "crescimento_12m"]
        ]
        st.dataframe(
            top20.assign(
                pct_fibra=top20["pct_fibra"] * 100,
                crescimento_12m=top20["crescimento_12m"] * 100,
                por_100_hab=top20["por_100_hab"].round(1),
            ),
            hide_index=True,
            width="stretch",
            height=738,
            column_config={
                "posicao": st.column_config.NumberColumn("#", width=32),
                "municipio": st.column_config.TextColumn("Município", width=165),
                "indice": st.column_config.ProgressColumn(
                    "Índice", format="%.0f", min_value=0, max_value=100, width=85
                ),
                "pct_fibra": st.column_config.NumberColumn("% fibra", format="%.0f%%", width=60),
                "por_100_hab": st.column_config.NumberColumn("/100 hab.", format="localized", width=72),
                "hhi": st.column_config.NumberColumn("HHI", format="%.0f", width=52),
                "crescimento_12m": st.column_config.NumberColumn("12 meses", format="%+.0f%%", width=76),
            },
        )

st.markdown(
    '<p class="rodape-pagina">FibraBI · dados abertos da Anatel e do IBGE · '
    '<a href="https://github.com/LucasPaton/fibrabi-banda-larga-powerbi">código no GitHub</a></p>',
    unsafe_allow_html=True,
)
