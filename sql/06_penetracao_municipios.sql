-- Pergunta: onde a internet fixa chega menos, em acessos por 100 habitantes (população do IBGE)?
WITH por_municipio AS (
    SELECT m.municipio, m.mesorregiao, m.populacao, SUM(f.acessos) AS acessos
    FROM fato_acessos f
    JOIN dim_municipio m USING (codigo_ibge)
    WHERE f.data_mes = (SELECT data_mes FROM mes_referencia)
    GROUP BY ALL
)
SELECT
    RANK() OVER (ORDER BY acessos / populacao) AS posicao,
    municipio,
    mesorregiao,
    populacao,
    acessos,
    ROUND(100.0 * acessos / populacao, 1) AS por_100_hab,
    ROUND(100.0 * acessos / populacao - 100.0 * SUM(acessos) OVER () / SUM(populacao) OVER (), 1)
        AS diferenca_para_o_es,
    NTILE(4) OVER (ORDER BY acessos / populacao) AS quartil
FROM por_municipio
ORDER BY posicao, municipio
