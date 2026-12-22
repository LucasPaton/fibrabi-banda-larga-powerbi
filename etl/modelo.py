"""Transforma a amostra (formato largo da Anatel) em um modelo estrela em CSV.

Fato: fato_acessos (mês x município x empresa x tecnologia x faixa x perfil).
Dimensões: dim_calendario, dim_municipio, dim_empresa, dim_tecnologia,
dim_faixa_velocidade, dim_perfil. Contexto nacional: fato_brasil_uf.
"""

import pandas as pd

from etl.config import AMOSTRA, MODELO

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]  # fmt: skip
ORDEM_FAIXA = {
    "0Kbps a 512Kbps": 1,
    "512kbps a 2Mbps": 2,
    "2Mbps a 12Mbps": 3,
    "12Mbps a 34Mbps": 4,
    "> 34Mbps": 5,
}
RENOMEAR = {
    "CNPJ": "cnpj",
    "Município": "municipio_origem",
    "Código IBGE Município": "codigo_ibge",
    "Faixa de Velocidade": "faixa_velocidade",
    "Tecnologia": "tecnologia",
    "Meio de Acesso": "meio_acesso",
    "Empresa": "empresa",
    "Grupo Econômico": "grupo_economico",
    "Porte da Prestadora": "porte",
    "Tipo de Pessoa": "tipo_pessoa",
    "Tipo de Produto": "tipo_produto",
}


def limpar(texto: pd.Series) -> pd.Series:
    return texto.str.strip()


def ler_es(pasta=AMOSTRA) -> pd.DataFrame:
    """Lê os arquivos es_<ano>.csv.gz e devolve um DataFrame longo: uma linha por mês com acessos."""
    partes = []
    for arq in sorted(pasta.glob("es_*.csv.gz")):
        df = pd.read_csv(arq, sep=";", dtype=str)
        meses = [c for c in df.columns if c[:2] == "20"]
        chaves = [c for c in df.columns if c not in meses]
        longo = df.melt(id_vars=chaves, value_vars=meses, var_name="mes", value_name="acessos")
        longo["acessos"] = pd.to_numeric(longo["acessos"], errors="coerce")
        partes.append(longo[longo["acessos"] > 0])  # vazio ou zero não é acesso
    df = pd.concat(partes, ignore_index=True)
    df = df.rename(columns=RENOMEAR)
    for col in ["cnpj", "empresa", "grupo_economico", "tecnologia", "meio_acesso", "faixa_velocidade",
                "tipo_pessoa", "tipo_produto", "porte"]:  # fmt: skip
        df[col] = limpar(df[col])
    df["acessos"] = df["acessos"].astype("int64")
    df["mbps"] = df["Velocidade"].str.replace(",", ".").astype(float)
    df["data_mes"] = pd.to_datetime(df["mes"] + "-01")
    return df


def criar_dim(df: pd.DataFrame, colunas: list[str], id_col: str) -> pd.DataFrame:
    dim = df[colunas].drop_duplicates().sort_values(colunas).reset_index(drop=True)
    dim.insert(0, id_col, range(1, len(dim) + 1))
    return dim


def dim_calendario(primeiro: pd.Timestamp, ultimo: pd.Timestamp) -> pd.DataFrame:
    dias = pd.date_range(primeiro, ultimo + pd.offsets.MonthEnd(0), freq="D")
    cal = pd.DataFrame({"data": dias})
    cal["data_mes"] = cal["data"].dt.to_period("M").dt.to_timestamp()
    cal["ano"] = cal["data"].dt.year
    cal["trimestre"] = cal["data"].dt.quarter
    cal["mes_num"] = cal["data"].dt.month
    cal["mes_nome"] = cal["mes_num"].map(lambda m: MESES[m - 1].capitalize())
    cal["mes_abrev"] = cal["mes_nome"].str[:3]
    cal["ano_mes"] = cal["data"].dt.strftime("%Y-%m")
    cal["ano_mes_ordem"] = cal["ano"] * 100 + cal["mes_num"]
    return cal


def construir(es: pd.DataFrame, brasil: pd.DataFrame, municipios: pd.DataFrame) -> dict[str, pd.DataFrame]:
    es = es.copy()
    # Atributos da empresa mudam com o tempo (nome fantasia, grupo): vale o mais recente.
    ultimo = es.sort_values("data_mes").groupby("cnpj").tail(1)
    d_empresa = (
        ultimo[["cnpj", "empresa", "grupo_economico", "porte"]].sort_values("cnpj").reset_index(drop=True)
    )

    d_tec = criar_dim(es, ["tecnologia", "meio_acesso"], "id_tecnologia")
    d_tec["eh_fibra"] = (d_tec["meio_acesso"] == "Fibra").astype(int)
    d_faixa = criar_dim(es, ["faixa_velocidade"], "id_faixa")
    d_faixa["ordem"] = d_faixa["faixa_velocidade"].map(ORDEM_FAIXA)
    d_faixa = d_faixa.sort_values("ordem").reset_index(drop=True)
    d_faixa["id_faixa"] = d_faixa["ordem"]
    d_perfil = criar_dim(es, ["tipo_pessoa", "tipo_produto"], "id_perfil")

    es["acessos_x_mbps"] = es["acessos"] * es["mbps"]
    es = (
        es.merge(d_tec, on=["tecnologia", "meio_acesso"])
        .merge(d_faixa[["id_faixa", "faixa_velocidade"]], on="faixa_velocidade")
        .merge(d_perfil, on=["tipo_pessoa", "tipo_produto"])
    )
    chaves = ["data_mes", "codigo_ibge", "cnpj", "id_tecnologia", "id_faixa", "id_perfil"]
    fato = es.groupby(chaves, as_index=False)[["acessos", "acessos_x_mbps"]].sum()
    fato["acessos_x_mbps"] = fato["acessos_x_mbps"].round(3)
    fato["data_mes"] = fato["data_mes"].dt.strftime("%Y-%m-%d")

    d_mun = municipios.copy()
    d_mun["codigo_ibge"] = d_mun["codigo_ibge"].astype(str)

    brasil = brasil.rename(columns={"UF": "uf", "mes": "data_mes"})
    brasil["data_mes"] = brasil["data_mes"] + "-01"

    cal = dim_calendario(es["data_mes"].min(), es["data_mes"].max())
    return {
        "fato_acessos": fato,
        "fato_brasil_uf": brasil,
        "dim_calendario": cal,
        "dim_municipio": d_mun,
        "dim_empresa": d_empresa,
        "dim_tecnologia": d_tec,
        "dim_faixa_velocidade": d_faixa,
        "dim_perfil": d_perfil,
    }


def tabelas(pasta_amostra=AMOSTRA) -> dict[str, pd.DataFrame]:
    """Monta o modelo em memória a partir da amostra versionada."""
    brasil = pd.read_csv(pasta_amostra / "brasil_uf_mes.csv")
    municipios = pd.read_csv(pasta_amostra / "ibge_municipios_es.csv", dtype={"codigo_ibge": str})
    return construir(ler_es(pasta_amostra), brasil, municipios)


def gerar(pasta_amostra=AMOSTRA, pasta_saida=MODELO) -> dict[str, pd.DataFrame]:
    tabelas_ = tabelas(pasta_amostra)
    pasta_saida.mkdir(parents=True, exist_ok=True)
    for nome, tabela in tabelas_.items():
        tabela.to_csv(pasta_saida / f"{nome}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
        print(f"{nome}: {len(tabela)} linhas")
    return tabelas_


if __name__ == "__main__":
    gerar()
