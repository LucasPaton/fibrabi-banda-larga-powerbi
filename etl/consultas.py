"""Roda as consultas de análise em sql/ com DuckDB sobre o modelo estrela.

As tabelas do modelo são montadas em memória a partir da amostra versionada e registradas
no DuckDB com o mesmo nome dos CSV de dados/modelo/. Rodar: python -m etl.consultas
"""

import duckdb
import pandas as pd

from etl import modelo
from etl.config import RAIZ

PASTA_SQL = RAIZ / "sql"


def conectar(tabelas: dict[str, pd.DataFrame] | None = None) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for nome, tabela in (tabelas or modelo.tabelas()).items():
        con.register(nome, tabela)
    con.execute(f"CREATE VIEW mes_referencia AS {ler('00_mes_referencia')}")
    return con


def ler(nome: str) -> str:
    return (PASTA_SQL / f"{nome}.sql").read_text(encoding="utf-8").strip().rstrip(";")


def consultar(con: duckdb.DuckDBPyConnection, nome: str) -> pd.DataFrame:
    return con.sql(ler(nome)).df()


def main() -> None:
    con = conectar()
    for arq in sorted(PASTA_SQL.glob("*.sql")):
        print(f"\n== {arq.stem} ==")
        print(consultar(con, arq.stem).head(10).to_string(index=False))


if __name__ == "__main__":
    main()
