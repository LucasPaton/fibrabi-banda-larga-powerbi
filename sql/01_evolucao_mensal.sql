-- Pergunta: como a base de acessos evolui mês a mês e ano a ano, e quanto cresceu no acumulado do ano?
-- Acessos são estoque: a variação compara meses, e o acumulado soma as adições líquidas do ano.
WITH mensal AS (
    SELECT
        CAST(f.data_mes AS DATE) AS mes,
        SUM(f.acessos) AS acessos,
        SUM(f.acessos) FILTER (WHERE t.eh_fibra = 1) AS acessos_fibra,
        COUNT(DISTINCT f.cnpj) AS empresas
    FROM fato_acessos f
    JOIN dim_tecnologia t USING (id_tecnologia)
    GROUP BY 1
),
variacoes AS (
    SELECT
        *,
        acessos - LAG(acessos) OVER (ORDER BY mes) AS adicoes_liquidas,
        acessos / LAG(acessos) OVER (ORDER BY mes) - 1 AS variacao_mes,
        acessos / LAG(acessos, 12) OVER (ORDER BY mes) - 1 AS variacao_ano
    FROM mensal
)
SELECT
    strftime(mes, '%Y-%m') AS mes,
    acessos,
    ROUND(acessos_fibra / acessos, 4) AS pct_fibra,
    empresas,
    adicoes_liquidas,
    ROUND(variacao_mes, 4) AS variacao_mes,
    ROUND(variacao_ano, 4) AS variacao_ano,
    SUM(adicoes_liquidas) OVER (PARTITION BY year(mes) ORDER BY mes) AS acumulado_no_ano
FROM variacoes
ORDER BY mes
