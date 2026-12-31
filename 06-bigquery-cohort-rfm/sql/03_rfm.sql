-- Segmentação RFM: recência, frequência e valor em quintis (5 = melhor).
-- A data de referência é o dia seguinte à última venda da base, não a data de hoje.
CREATE OR REPLACE TABLE varejo.rfm AS
WITH metricas AS (
  SELECT
    cliente_id,
    DATE_DIFF((SELECT DATE_ADD(MAX(data_compra), INTERVAL 1 DAY) FROM varejo.vendas), MAX(data_compra), DAY) AS recencia,
    COUNT(DISTINCT pedido) AS frequencia,
    SUM(receita)           AS valor
  FROM varejo.vendas
  GROUP BY cliente_id
), notas AS (
  SELECT
    *,
    -- cliente_id desempata: sem ele, a mesma consulta poderia dar notas diferentes a cada execução
    NTILE(5) OVER (ORDER BY recencia DESC, cliente_id)  AS r,
    NTILE(5) OVER (ORDER BY frequencia, cliente_id)     AS f,
    NTILE(5) OVER (ORDER BY valor, cliente_id)          AS m
  FROM metricas
)
SELECT
  *,
  CASE
    WHEN r >= 4 AND f >= 4 THEN 'Campeões'
    WHEN r = 3  AND f >= 4 THEN 'Fiéis'
    WHEN r <= 2 AND f >= 4 THEN 'Em risco'
    WHEN r >= 4            THEN 'Novos ou promissores'
    WHEN r = 3             THEN 'Precisam de atenção'
    ELSE 'Perdidos'
  END AS segmento
FROM notas;
