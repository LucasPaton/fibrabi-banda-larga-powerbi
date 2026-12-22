-- Pergunta: quem lidera em cada município e com que folga sobre a segunda colocada?
WITH por_empresa AS (
    SELECT m.municipio, e.empresa, SUM(f.acessos) AS acessos
    FROM fato_acessos f
    JOIN dim_municipio m USING (codigo_ibge)
    JOIN dim_empresa e USING (cnpj)
    WHERE f.data_mes = (SELECT data_mes FROM mes_referencia)
    GROUP BY ALL
),
ranqueado AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY municipio ORDER BY acessos DESC, empresa) AS posicao,
        acessos / SUM(acessos) OVER (PARTITION BY municipio) AS participacao
    FROM por_empresa
)
SELECT
    l.municipio,
    l.empresa AS lider,
    ROUND(l.participacao, 4) AS participacao_lider,
    s.empresa AS segunda,
    ROUND(l.participacao - COALESCE(s.participacao, 0), 4) AS folga
FROM ranqueado l
LEFT JOIN ranqueado s ON s.municipio = l.municipio AND s.posicao = 2
WHERE l.posicao = 1
ORDER BY participacao_lider DESC, municipio
