-- Pergunta: qual é o último mês com dados completos?
-- A Anatel publica o mês mais recente antes de todas as empresas enviarem os dados. Um mês conta
-- como incompleto quando informam menos de 95% das empresas do mês anterior. As demais consultas
-- usam a view mes_referencia, criada a partir desta consulta.
WITH empresas AS (
    SELECT data_mes, COUNT(DISTINCT cnpj) AS empresas
    FROM fato_acessos
    GROUP BY data_mes
),
marcado AS (
    SELECT
        data_mes,
        empresas < 0.95 * LAG(empresas) OVER (ORDER BY data_mes) AS incompleto
    FROM empresas
)
SELECT MAX(data_mes) AS data_mes
FROM marcado
WHERE NOT COALESCE(incompleto, FALSE)
