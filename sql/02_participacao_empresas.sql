-- Pergunta: quem lidera o mercado e quantas empresas somam 80% dos acessos (curva de Pareto)?
WITH por_empresa AS (
    SELECT e.empresa, e.porte, SUM(f.acessos) AS acessos
    FROM fato_acessos f
    JOIN dim_empresa e USING (cnpj)
    WHERE f.data_mes = (SELECT data_mes FROM mes_referencia)
    GROUP BY ALL
)
SELECT
    RANK() OVER (ORDER BY acessos DESC) AS posicao,
    empresa,
    porte,
    acessos,
    ROUND(acessos / SUM(acessos) OVER (), 4) AS participacao,
    ROUND(SUM(acessos) OVER (ORDER BY acessos DESC, empresa ROWS UNBOUNDED PRECEDING)
          / SUM(acessos) OVER (), 4) AS participacao_acumulada
FROM por_empresa
ORDER BY posicao, empresa
