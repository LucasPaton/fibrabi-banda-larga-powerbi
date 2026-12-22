-- Pergunta: quanto o ES representa no Brasil e como sua fibra se compara à das outras UFs?
WITH uf AS (
    SELECT
        uf,
        CAST(data_mes AS DATE) AS mes,
        acessos,
        acessos_fibra / acessos AS pct_fibra
    FROM fato_brasil_uf
)
SELECT
    strftime(mes, '%Y-%m') AS mes,
    acessos,
    ROUND(acessos / SUM(acessos) OVER (PARTITION BY mes), 4) AS participacao_no_brasil,
    ROUND(pct_fibra, 4) AS pct_fibra_es,
    ROUND(SUM(pct_fibra * acessos) OVER (PARTITION BY mes) / SUM(acessos) OVER (PARTITION BY mes), 4)
        AS pct_fibra_brasil,
    RANK() OVER (PARTITION BY mes ORDER BY pct_fibra DESC) AS posicao_fibra_entre_ufs
FROM uf
QUALIFY uf = 'ES'
ORDER BY mes
