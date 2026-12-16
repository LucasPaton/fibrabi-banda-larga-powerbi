import pandas as pd
import pytest

from etl import modelo
from etl.config import AMOSTRA


@pytest.fixture(scope="module")
def tabelas(tmp_path_factory):
    return modelo.gerar(AMOSTRA, tmp_path_factory.mktemp("modelo"))


def test_chaves_unicas_nas_dimensoes(tabelas):
    chaves = {
        "dim_calendario": ["data"],
        "dim_municipio": ["codigo_ibge"],
        "dim_empresa": ["cnpj"],
        "dim_tecnologia": ["id_tecnologia"],
        "dim_faixa_velocidade": ["id_faixa"],
        "dim_perfil": ["id_perfil"],
    }
    for nome, cols in chaves.items():
        assert not tabelas[nome].duplicated(cols).any(), nome
    assert not tabelas["dim_tecnologia"].duplicated(["tecnologia", "meio_acesso"]).any()


def test_fato_nao_tem_linha_sem_dimensao(tabelas):
    fato = tabelas["fato_acessos"]
    relacoes = {
        "data_mes": tabelas["dim_calendario"]["data_mes"].dt.strftime("%Y-%m-%d"),
        "codigo_ibge": tabelas["dim_municipio"]["codigo_ibge"],
        "cnpj": tabelas["dim_empresa"]["cnpj"],
        "id_tecnologia": tabelas["dim_tecnologia"]["id_tecnologia"],
        "id_faixa": tabelas["dim_faixa_velocidade"]["id_faixa"],
        "id_perfil": tabelas["dim_perfil"]["id_perfil"],
    }
    for coluna, valores in relacoes.items():
        assert fato[coluna].isin(valores).all(), coluna


def test_grao_do_fato_e_acessos_positivos(tabelas):
    fato = tabelas["fato_acessos"]
    chaves = ["data_mes", "codigo_ibge", "cnpj", "id_tecnologia", "id_faixa", "id_perfil"]
    assert not fato.duplicated(chaves).any()
    assert (fato["acessos"] > 0).all()


def test_totais_batem_com_a_origem(tabelas):
    """Soma por mês do modelo == soma das colunas de mês nos arquivos da amostra."""
    esperado = {}
    for arq in AMOSTRA.glob("es_*.csv.gz"):
        df = pd.read_csv(arq, sep=";", dtype=str)
        for col in (c for c in df.columns if c[:2] == "20"):
            esperado[col] = int(pd.to_numeric(df[col]).sum())
    fato = tabelas["fato_acessos"]
    obtido = fato.groupby(fato["data_mes"].str[:7])["acessos"].sum().to_dict()
    assert obtido == esperado


def test_es_do_fato_bate_com_o_agregado_do_brasil(tabelas):
    fato = tabelas["fato_acessos"].groupby("data_mes")["acessos"].sum()
    br = tabelas["fato_brasil_uf"]
    es = br[br["uf"] == "ES"].set_index("data_mes")["acessos"]
    assert fato.to_dict() == es.to_dict()


def test_calendario_continuo_e_em_portugues(tabelas):
    cal = tabelas["dim_calendario"]
    assert (cal["data"].diff().dropna() == pd.Timedelta(days=1)).all()
    assert cal.loc[cal["mes_num"] == 3, "mes_nome"].iloc[0] == "Março"


def test_limpeza_remove_espacos_e_zeros():
    df = pd.DataFrame({"x": ["  a ", "b"]})
    assert modelo.limpar(df["x"]).tolist() == ["a", "b"]
    es = modelo.ler_es()
    assert (es["acessos"] > 0).all()
    assert (es["empresa"] == es["empresa"].str.strip()).all()
