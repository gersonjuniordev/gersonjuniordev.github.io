-- Uma linha por mês. Séries diárias entram pelo último valor (Selic) ou pela média (dólar).
CREATE OR REPLACE VIEW visao_mensal AS
WITH base AS (
    SELECT date_trunc('month', f.data)::DATE AS mes,
           MAX_BY(f.valor, f.data) FILTER (s.nome = 'selic_meta')  AS selic_fim_mes,
           AVG(f.valor)            FILTER (s.nome = 'dolar_venda') AS dolar_medio,
           MAX(f.valor)            FILTER (s.nome = 'ipca')        AS ipca_mes,
           MAX(f.valor)            FILTER (s.nome = 'desemprego')  AS desemprego,
           MAX(f.valor)            FILTER (s.nome = 'inadimplencia_pf') AS inadimplencia_pf
    FROM fato_indicador f
    JOIN dim_serie s USING (codigo)
    GROUP BY 1
), acumulado AS (
    SELECT *,
           -- inflação composta: soma dos logs de 12 meses, só quando a janela está completa
           CASE WHEN COUNT(ipca_mes) OVER j = 12
                THEN 100 * (EXP(SUM(LN(1 + ipca_mes / 100)) OVER j) - 1) END AS ipca_12m
    FROM base
    WINDOW j AS (ORDER BY mes ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
)
SELECT *,
       -- juro real pela equação de Fisher
       100 * ((1 + selic_fim_mes / 100) / (1 + ipca_12m / 100) - 1) AS juro_real_12m
FROM acumulado
ORDER BY mes;
