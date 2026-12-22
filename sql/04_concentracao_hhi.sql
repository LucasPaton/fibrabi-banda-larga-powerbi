-- Pergunta: quão concentrado é o mercado em cada município (índice Herfindahl-Hirschman)?
-- HHI = soma dos quadrados das participações em %, de 0 a 10.000. Faixas usuais:
-- abaixo de 1.500 competitivo, de 1.500 a 2.500 moderado, acima de 2.500 alto.
WITH participacao AS (
    SELECT
        m.municipio,
        e.empresa,
        100.0 * SUM(f.acessos) / SUM(SUM(f.acessos)) OVER (PARTITION BY m.municipio) AS pct
    FROM fato_acessos f
    JOIN dim_municipio m USING (codigo_ibge)
    JOIN dim_empresa e USING (cnpj)
    WHERE f.data_mes = (SELECT data_mes FROM mes_referencia)
    GROUP BY m.municipio, e.empresa
)
SELECT
    municipio,
    COUNT(*) AS empresas,
    ROUND(SUM(pct * pct)) AS hhi,
    CASE
        WHEN SUM(pct * pct) < 1500 THEN 'competitivo'
        WHEN SUM(pct * pct) <= 2500 THEN 'moderado'
        ELSE 'alto'
    END AS concentracao
FROM participacao
GROUP BY municipio
ORDER BY hhi DESC, municipio
