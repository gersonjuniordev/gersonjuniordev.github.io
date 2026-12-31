CREATE OR REPLACE TABLE varejo.resumo_segmentos AS
SELECT
  segmento,
  COUNT(*)                                                      AS clientes,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)              AS pct_clientes,
  ROUND(SUM(valor), 2)                                          AS receita,
  ROUND(100 * SUM(valor) / SUM(SUM(valor)) OVER (), 1)          AS pct_receita,
  ROUND(AVG(recencia), 0)                                       AS recencia_media_dias,
  ROUND(AVG(frequencia), 1)                                     AS pedidos_por_cliente
FROM varejo.rfm
GROUP BY segmento;
