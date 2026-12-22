-- Pergunta: quais empresas mais ganharam e mais perderam acessos em 12 meses?
-- Compara a mediana dos 3 meses até o mês de referência com a dos mesmos 3 meses um ano antes.
-- A mediana evita que um mês sem envio (a R7 não informou set/2025, por exemplo) vire ganho ou perda.
WITH ref AS (SELECT CAST(data_mes AS DATE) AS mes FROM mes_referencia),
mensal AS (
    SELECT e.empresa, e.porte, CAST(f.data_mes AS DATE) AS mes, SUM(f.acessos) AS acessos
    FROM fato_acessos f
    JOIN dim_empresa e USING (cnpj)
    GROUP BY ALL
),
bases AS (
    SELECT
        m.empresa,
        m.porte,
        MEDIAN(m.acessos) FILTER (WHERE m.mes > r.mes - INTERVAL 3 MONTH AND m.mes <= r.mes) AS atual,
        MEDIAN(m.acessos) FILTER (
            WHERE m.mes > r.mes - INTERVAL 15 MONTH AND m.mes <= r.mes - INTERVAL 12 MONTH
        ) AS ano_antes
    FROM mensal m
    CROSS JOIN ref r
    GROUP BY m.empresa, m.porte
)
SELECT
    RANK() OVER (ORDER BY COALESCE(atual, 0) - COALESCE(ano_antes, 0) DESC) AS posicao_ganho,
    empresa,
    porte,
    COALESCE(atual, 0) AS acessos,
    COALESCE(ano_antes, 0) AS acessos_12m_antes,
    COALESCE(atual, 0) - COALESCE(ano_antes, 0) AS adicoes_liquidas,
    ROUND(atual / ano_antes - 1, 4) AS crescimento
FROM bases
ORDER BY posicao_ganho, empresa
