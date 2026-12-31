-- Camada tratada. Particionada por mês e clusterizada por cliente: as consultas de cohort e RFM leem menos dados.
CREATE OR REPLACE TABLE varejo.vendas
PARTITION BY DATE_TRUNC(data_compra, MONTH)
CLUSTER BY cliente_id AS
SELECT
  CAST(customer_id AS INT64)          AS cliente_id,
  invoice                             AS pedido,
  stock_code                          AS produto,
  DATE(invoice_date)                  AS data_compra,
  country                             AS pais,
  quantity                            AS quantidade,
  ROUND(quantity * price, 2)          AS receita
FROM varejo.bruto
WHERE customer_id IS NOT NULL             -- sem cliente não há recompra para medir
  AND NOT STARTS_WITH(invoice, 'C')       -- C = cancelamento
  AND quantity > 0
  AND price > 0;
