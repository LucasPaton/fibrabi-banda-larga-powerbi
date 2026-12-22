# Consultas de análise (SQL)

Perguntas de negócio respondidas em SQL sobre o modelo estrela, com [DuckDB](https://duckdb.org).
Cada arquivo começa com a pergunta que responde. Todas usam o **mês de referência** (último mês com
dados completos, definido em `00_mes_referencia.sql`), e não o último mês publicado, que costuma vir
incompleto.

```bash
python -m etl.consultas     # roda todas e imprime as 10 primeiras linhas de cada
```

O `etl/consultas.py` monta o modelo a partir da amostra versionada e registra as tabelas no DuckDB
com os mesmos nomes dos CSV de `dados/modelo/` (`fato_acessos`, `dim_empresa`...). O teste
`tests/test_analise.py` roda todas, confere as colunas e compara os resultados com os cálculos em
Python do painel.

| Pergunta | Arquivo | Técnicas |
|---|---|---|
| Qual é o último mês com dados completos? | [`00_mes_referencia.sql`](00_mes_referencia.sql) | `LAG`, CTE |
| Como a base evolui mês a mês e ano a ano, e quanto cresceu no acumulado do ano? | [`01_evolucao_mensal.sql`](01_evolucao_mensal.sql) | `LAG(…, 12)`, soma acumulada por ano, `FILTER` |
| Quem lidera o mercado e quantas empresas somam 80% dos acessos? | [`02_participacao_empresas.sql`](02_participacao_empresas.sql) | `RANK`, participação, Pareto acumulado |
| Quem lidera em cada município e com que folga? | [`03_lider_por_municipio.sql`](03_lider_por_municipio.sql) | `ROW_NUMBER` por município, autojunção |
| Quão concentrado é o mercado em cada município? | [`04_concentracao_hhi.sql`](04_concentracao_hhi.sql) | HHI, janela sobre agregado, `CASE` |
| Onde a fibra ainda é minoria e quanto avançou em 12 meses? | [`05_fibra_municipios.sql`](05_fibra_municipios.sql) | `INTERVAL`, `LEFT JOIN` no mesmo mês do ano anterior |
| Onde a internet fixa chega menos (acessos por 100 habitantes)? | [`06_penetracao_municipios.sql`](06_penetracao_municipios.sql) | `NTILE` (quartis), diferença para a média do ES |
| Quais empresas mais ganharam e perderam acessos em 12 meses? | [`07_crescimento_empresas.sql`](07_crescimento_empresas.sql) | `MEDIAN … FILTER`, janelas de 3 meses |
| Quanto o ES representa no Brasil e como sua fibra se compara à das outras UFs? | [`08_es_no_brasil.sql`](08_es_no_brasil.sql) | `RANK` por mês, `QUALIFY` |
