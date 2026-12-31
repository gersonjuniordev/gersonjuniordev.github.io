-- Retenção: de quem comprou pela 1ª vez no mês X, quantos % voltaram a comprar N meses depois?
CREATE OR REPLACE TABLE varejo.cohort AS
WITH atividade AS (
  SELECT DISTINCT cliente_id, DATE_TRUNC(data_compra, MONTH) AS mes
  FROM varejo.vendas
), primeira AS (
  SELECT cliente_id, MIN(mes) AS cohort
  FROM atividade
  GROUP BY cliente_id
), contagem AS (
  SELECT p.cohort, DATE_DIFF(a.mes, p.cohort, MONTH) AS mes_n, COUNT(*) AS clientes
  FROM atividade AS a
  JOIN primeira AS p USING (cliente_id)
  GROUP BY p.cohort, mes_n
)
SELECT
  cohort,
  mes_n,
  clientes,
  ROUND(100 * SAFE_DIVIDE(clientes, FIRST_VALUE(clientes) OVER (PARTITION BY cohort ORDER BY mes_n)), 1) AS retencao_pct
FROM contagem;
