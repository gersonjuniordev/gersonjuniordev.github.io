-- % de vagas que citam cada ferramenta, no geral e por nível
WITH base AS (
    SELECT nivel, COUNT(*) AS n FROM vagas GROUP BY nivel
), citacoes AS (
    SELECT p.ferramenta, v.nivel, COUNT(*) AS n
    FROM pedidos p JOIN vagas v USING (id)
    GROUP BY ALL
)
SELECT c.ferramenta,
       ROUND(100.0 * SUM(c.n) / (SELECT COUNT(*) FROM vagas), 1)                       AS pct_geral,
       ROUND(100.0 * COALESCE(SUM(c.n) FILTER (c.nivel = 'Júnior'), 0) / MAX(j.n), 1)  AS pct_junior,
       ROUND(100.0 * COALESCE(SUM(c.n) FILTER (c.nivel = 'Pleno'), 0) / MAX(pl.n), 1)  AS pct_pleno,
       ROUND(100.0 * COALESCE(SUM(c.n) FILTER (c.nivel = 'Sênior'), 0) / MAX(s.n), 1)  AS pct_senior
FROM citacoes c
CROSS JOIN (SELECT n FROM base WHERE nivel = 'Júnior') j
CROSS JOIN (SELECT n FROM base WHERE nivel = 'Pleno') pl
CROSS JOIN (SELECT n FROM base WHERE nivel = 'Sênior') s
GROUP BY c.ferramenta
ORDER BY pct_geral DESC;
