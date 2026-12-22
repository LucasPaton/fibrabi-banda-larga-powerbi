-- Pergunta: onde a fibra ainda é minoria e quanto ela avançou em 12 meses em cada município?
WITH fibra AS (
    SELECT
        m.municipio,
        CAST(f.data_mes AS DATE) AS mes,
        SUM(f.acessos) FILTER (WHERE t.eh_fibra = 1) / SUM(f.acessos) AS pct_fibra
    FROM fato_acessos f
    JOIN dim_municipio m USING (codigo_ibge)
    JOIN dim_tecnologia t USING (id_tecnologia)
    GROUP BY ALL
),
ref AS (SELECT CAST(data_mes AS DATE) AS mes FROM mes_referencia)
SELECT
    RANK() OVER (ORDER BY a.pct_fibra) AS posicao,
    a.municipio,
    ROUND(COALESCE(a.pct_fibra, 0), 4) AS pct_fibra,
    ROUND(COALESCE(b.pct_fibra, 0), 4) AS pct_fibra_12m_antes,
    ROUND(100 * (COALESCE(a.pct_fibra, 0) - COALESCE(b.pct_fibra, 0)), 1) AS avanco_pp
FROM fibra a
JOIN ref ON a.mes = ref.mes
LEFT JOIN fibra b ON b.municipio = a.municipio AND b.mes = ref.mes - INTERVAL 12 MONTH
ORDER BY posicao, municipio
