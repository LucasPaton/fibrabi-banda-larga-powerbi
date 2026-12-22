"""Filtra os arquivos brutos e gera a amostra versionada em dados/amostra/.

Saídas:
- es_<ano>.csv.gz        linhas do Espírito Santo, no formato largo original da Anatel;
- brasil_uf_mes.csv      totais do Brasil por UF e mês (contexto: participação do ES);
- ibge_municipios_es.csv municípios do ES com população estimada (IBGE);
- fonte.json             de onde vieram os dados e quando foram baixados.
"""

import json
import shutil

import pandas as pd

from etl.config import AMOSTRA, BRUTO, UF_RECORTE

# mtime fixo e fim de linha "\n": o mesmo conteúdo gera os mesmos bytes em qualquer sistema, e a
# atualização automática só commita quando os dados mudam
GZIP = {"method": "gzip", "mtime": 0}


def meses(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c[:2] == "20"]


def extrair_anatel() -> None:
    arquivos = json.loads((BRUTO / "fonte.json").read_text(encoding="utf-8"))["anatel_arquivos"]
    for antigo in AMOSTRA.glob("es_*.csv.gz"):  # anos que saíram da janela
        antigo.unlink()
    brasil = []
    for nome in arquivos:
        ano = nome.split("_")[4]
        partes_es = []
        for bloco in pd.read_csv(BRUTO / nome, sep=";", encoding="utf-8-sig", dtype=str, chunksize=200_000):
            cols = meses(bloco)
            bloco[cols] = bloco[cols].apply(pd.to_numeric)
            bloco["fibra"] = bloco["Meio de Acesso"] == "Fibra"
            brasil.append(bloco.groupby(["UF", "fibra"])[cols].sum().reset_index())
            partes_es.append(bloco[bloco["UF"] == UF_RECORTE].drop(columns="fibra"))
        es = pd.concat(partes_es)
        es.to_csv(
            AMOSTRA / f"es_{ano}.csv.gz",
            sep=";",
            index=False,
            encoding="utf-8",
            compression=GZIP,
            lineterminator="\n",
        )
        print(f"es_{ano}: {len(es)} linhas")

    # Junta os anos: cada ano tem suas colunas de mês, então empilhamos no formato longo.
    longo = []
    for tabela in brasil:
        cols = meses(tabela)
        longo.append(
            tabela.melt(id_vars=["UF", "fibra"], value_vars=cols, var_name="mes", value_name="acessos")
        )
    b = pd.concat(longo).groupby(["UF", "fibra", "mes"], as_index=False)["acessos"].sum()
    b["acessos"] = b["acessos"].astype("int64")
    p = b.pivot_table(index=["UF", "mes"], columns="fibra", values="acessos", aggfunc="sum", fill_value=0)
    p = p.rename(columns={False: "acessos_outros", True: "acessos_fibra"}).reset_index()
    p["acessos"] = p["acessos_outros"] + p["acessos_fibra"]
    p[["UF", "mes", "acessos", "acessos_fibra"]].to_csv(
        AMOSTRA / "brasil_uf_mes.csv", index=False, lineterminator="\n"
    )


def extrair_ibge() -> None:
    pop = json.loads((BRUTO / "ibge_populacao.json").read_text(encoding="utf-8"))
    series = pop[0]["resultados"][0]["series"]
    populacao = {int(s["localidade"]["id"]): int(next(iter(s["serie"].values()))) for s in series}
    ano = next(iter(series[0]["serie"]))

    munis = json.loads((BRUTO / "ibge_municipios.json").read_text(encoding="utf-8"))
    linhas = []
    for m in munis:
        micro = m["microrregiao"]
        linhas.append(
            {
                "codigo_ibge": m["id"],
                "municipio": m["nome"],
                "microrregiao": micro["nome"],
                "mesorregiao": micro["mesorregiao"]["nome"],
                "populacao": populacao[m["id"]],
                "ano_populacao": int(ano),
            }
        )
    pd.DataFrame(linhas).to_csv(AMOSTRA / "ibge_municipios_es.csv", index=False, lineterminator="\n")


def main() -> None:
    AMOSTRA.mkdir(parents=True, exist_ok=True)
    extrair_anatel()
    extrair_ibge()
    shutil.copy(BRUTO / "fonte.json", AMOSTRA / "fonte.json")


if __name__ == "__main__":
    main()
