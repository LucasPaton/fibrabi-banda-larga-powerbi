"""Consultas SQL (DuckDB), índice de oportunidade e achados, sobre a amostra versionada."""

import itertools

import pandas as pd
import pytest

from app import calculos as c
from etl import consultas as q

COLUNAS = {
    "00_mes_referencia": ["data_mes"],
    "01_evolucao_mensal": ["mes", "acessos", "pct_fibra", "empresas", "adicoes_liquidas",
                           "variacao_mes", "variacao_ano", "acumulado_no_ano"],
    "02_participacao_empresas": ["posicao", "empresa", "porte", "acessos", "participacao",
                                 "participacao_acumulada"],
    "03_lider_por_municipio": ["municipio", "lider", "participacao_lider", "segunda", "folga"],
    "04_concentracao_hhi": ["municipio", "empresas", "hhi", "concentracao"],
    "05_fibra_municipios": ["posicao", "municipio", "pct_fibra", "pct_fibra_12m_antes", "avanco_pp"],
    "06_penetracao_municipios": ["posicao", "municipio", "mesorregiao", "populacao", "acessos",
                                 "por_100_hab", "diferenca_para_o_es", "quartil"],
    "07_crescimento_empresas": ["posicao_ganho", "empresa", "porte", "acessos", "acessos_12m_antes",
                                "adicoes_liquidas", "crescimento"],
    "08_es_no_brasil": ["mes", "acessos", "participacao_no_brasil", "pct_fibra_es", "pct_fibra_brasil",
                        "posicao_fibra_entre_ufs"],
}  # fmt: skip


@pytest.fixture(scope="module")
def dados():
    df, brasil = c.carregar_tabela()
    return df, brasil


@pytest.fixture(scope="module")
def resultados():
    con = q.conectar()
    return {nome: q.consultar(con, nome) for nome in COLUNAS}


def test_todas_as_consultas_rodam_com_as_colunas_esperadas(resultados):
    arquivos = {a.stem for a in q.PASTA_SQL.glob("*.sql")}
    assert arquivos == set(COLUNAS)
    for nome, colunas in COLUNAS.items():
        assert list(resultados[nome].columns) == colunas, nome
        assert len(resultados[nome]) > 0, nome


def test_sql_bate_com_os_calculos_em_python(resultados, dados):
    df, _ = dados
    mes = c.ultimo_mes_completo(df)
    assert str(resultados["00_mes_referencia"]["data_mes"].iloc[0])[:7] == mes

    evo = resultados["01_evolucao_mensal"].set_index("mes")
    assert evo["acessos"].to_dict() == df.groupby("mes")["acessos"].sum().to_dict()
    # o acumulado do ano em dezembro é dezembro menos dezembro do ano anterior
    dez = [m for m in evo.index if m.endswith("-12")]
    for antes, depois in itertools.pairwise(dez):
        assert evo.loc[depois, "acumulado_no_ano"] == evo.loc[depois, "acessos"] - evo.loc[antes, "acessos"]

    part = resultados["02_participacao_empresas"]
    assert part["posicao"].is_monotonic_increasing
    assert part["participacao_acumulada"].iloc[-1] == pytest.approx(1, abs=1e-3)

    df_mes = df[df["mes"] == mes]
    hhi = resultados["04_concentracao_hhi"].set_index("municipio")["hhi"]
    assert hhi.to_dict() == pytest.approx(c.hhi(df_mes, "municipio").round().to_dict())
    assert len(resultados["03_lider_por_municipio"]) == 78

    pen = resultados["06_penetracao_municipios"].set_index("municipio")["por_100_hab"]
    ref = c.municipios(df_mes).set_index("municipio")["por_100_hab"].round(1)
    assert pen.to_dict() == pytest.approx(ref.to_dict(), abs=0.051)

    cresc = resultados["07_crescimento_empresas"]
    porte = cresc.groupby("porte")[["acessos", "acessos_12m_antes"]].sum()
    assert porte.loc["Pequeno Porte", "acessos"] > porte.loc["Pequeno Porte", "acessos_12m_antes"]

    es = resultados["08_es_no_brasil"]
    assert len(es) == df["mes"].nunique()
    assert es["participacao_no_brasil"].between(0.01, 0.03).all()


@pytest.mark.referencia
def test_valores_de_referencia(resultados, dados):
    evo = resultados["01_evolucao_mensal"].set_index("mes")
    assert str(resultados["00_mes_referencia"]["data_mes"].iloc[0])[:7] == "2026-09"
    assert evo.loc["2026-10", "acessos"] == 1_114_283
    assert evo.loc["2026-10", "variacao_mes"] == pytest.approx(-0.0368, abs=1e-4)
    assert resultados["02_participacao_empresas"]["empresa"].iloc[0] == "VIVO"
    assert c.achados(*dados)[0]["numero"] == "82,4%"


def _sintetico(municipios: dict[str, dict]) -> pd.DataFrame:
    """Uma linha por município, mês e empresa com acessos, fibra e população controlados."""
    linhas = []
    for nome, d in municipios.items():
        for mes, acessos in (("2025-09", d["antes"]), ("2026-09", d["agora"])):
            for i, fatia in enumerate(d["fatias"]):
                total = acessos * fatia
                linhas += [
                    {"mes": mes, "municipio": nome, "populacao": d["pop"], "empresa": f"E{i}",
                     "cnpj": str(i), "eh_fibra": 1, "acessos": total * d["fibra"], "acessos_x_mbps": 0},
                    {"mes": mes, "municipio": nome, "populacao": d["pop"], "empresa": f"E{i}",
                     "cnpj": str(i), "eh_fibra": 0, "acessos": total * (1 - d["fibra"]), "acessos_x_mbps": 0},
                ]  # fmt: skip
    return pd.DataFrame(linhas)


def test_indice_premia_quem_tem_espaco_para_crescer():
    df = _sintetico(
        {
            # pouca fibra, poucos acessos por habitante, mercado dividido e crescendo
            "Melhor": {"pop": 1000, "antes": 100, "agora": 150, "fibra": 0.3, "fatias": [0.25] * 4},
            "Meio": {"pop": 1000, "antes": 200, "agora": 220, "fibra": 0.6, "fatias": [0.5, 0.5]},
            # muita fibra, saturado, monopólio e encolhendo
            "Pior": {"pop": 1000, "antes": 500, "agora": 450, "fibra": 0.95, "fatias": [1.0]},
        }
    )
    idx = c.indice_oportunidade(df, "2026-09").set_index("municipio")
    assert idx.loc["Melhor", "indice"] == pytest.approx(100)
    assert idx.loc["Pior", "indice"] == pytest.approx(0)
    assert idx.loc["Meio", "indice"] == pytest.approx(50)
    assert idx["posicao"].tolist() == [1, 2, 3]
    assert idx.loc["Pior", "hhi"] == pytest.approx(10_000)
    assert idx.loc["Melhor", "crescimento_12m"] == pytest.approx(0.5)


def test_pesos_do_indice():
    assert sum(c.PESOS_OPORTUNIDADE.values()) == pytest.approx(1)
    df = _sintetico(
        {
            "A": {"pop": 1000, "antes": 100, "agora": 100, "fibra": 0.2, "fatias": [1.0]},
            "B": {"pop": 1000, "antes": 100, "agora": 100, "fibra": 0.9, "fatias": [1.0]},
        }
    )
    # só a fibra difere: com todo o peso nela, A vale 100; sem peso nela, empatam
    so_fibra = c.indice_oportunidade(df, "2026-09", {"fibra_baixa": 1}).set_index("municipio")
    assert so_fibra.loc["A", "indice"] == 100 and so_fibra.loc["B", "indice"] == 0
    sem_fibra = c.indice_oportunidade(df, "2026-09", {"concorrencia": 1}).set_index("municipio")
    assert sem_fibra.loc["A", "indice"] == sem_fibra.loc["B", "indice"]


def test_normalizar_vai_de_0_a_100_e_zera_ausentes():
    n = c.normalizar(pd.Series([10.0, 1000.0, 20.0, None]))
    assert n.tolist() == [0, 100, 50, 0]


def test_indice_real_e_achados(dados):
    df, brasil = dados
    idx = c.indice_oportunidade(df, c.ultimo_mes_completo(df))
    assert len(idx) == 78 and idx["indice"].between(0, 100).all()
    assert idx["indice"].is_monotonic_decreasing
    lista = c.achados(df, brasil)
    assert 4 <= len(lista) <= 6
    assert all(a["numero"] and a["texto"] and a["recomendacao"] for a in lista)
