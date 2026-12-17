"""Os indicadores do painel em Streamlit batem com os de referência do README (out/2026, ES)."""

import pytest

from app import calculos as c


@pytest.fixture(scope="module")
def tabela():
    return c.carregar_tabela()


def test_indicadores_de_referencia(tabela):
    df, _ = tabela
    populacao = int(df.drop_duplicates("municipio")["populacao"].sum())
    ind = c.indicadores(df, "2026-10", populacao)
    assert ind["acessos"] == 1_114_283
    assert ind["pct_fibra"] == pytest.approx(0.8211, abs=1e-4)
    assert ind["velocidade_media"] == pytest.approx(520.4, abs=0.1)
    assert ind["variacao_mes"] == pytest.approx(-0.0368, abs=1e-4)
    assert ind["mes_incompleto"]


def test_participacao_soma_um_e_agrupa_demais(tabela):
    df, _ = tabela
    part = c.participacao(df[df["mes"] == "2026-10"], "empresa", topo=10)
    assert len(part) == 11 and part["empresa"].iloc[-1] == "Demais"
    assert part["participacao"].sum() == pytest.approx(1)


def test_municipios_tem_os_78(tabela):
    df, _ = tabela
    m = c.municipios(df[df["mes"] == "2026-10"])
    assert len(m) == 78
    assert m["pct_fibra"].between(0, 1).all()
