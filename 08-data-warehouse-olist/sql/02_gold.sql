-- Gold: esquema estrela para BI. Grão do fato: um item de pedido.
CREATE SCHEMA IF NOT EXISTS gold;

CREATE OR REPLACE TABLE gold.dim_data AS
SELECT d::DATE AS data, year(d) AS ano, month(d) AS mes, quarter(d) AS trimestre,
       strftime(d, '%Y-%m') AS ano_mes, isodow(d) AS dia_semana
FROM generate_series(DATE '2016-01-01', DATE '2018-12-31', INTERVAL 1 DAY) t(d);

-- SCD tipo 2: o mesmo cliente muda de cidade entre compras. Cada mudança abre uma versão com vigência.
CREATE OR REPLACE TABLE gold.dim_cliente AS
WITH historico AS (
    SELECT c.customer_unique_id AS cliente_id, c.customer_state AS uf, c.customer_city AS cidade, p.comprado_em,
           LAG((c.customer_state, c.customer_city)) OVER w AS anterior
    FROM silver.pedidos p
    JOIN bronze.customers c ON c.customer_id = p.cliente_pedido_id
    WINDOW w AS (PARTITION BY c.customer_unique_id ORDER BY p.comprado_em, p.pedido_id)
), mudancas AS (
    SELECT cliente_id, uf, cidade, comprado_em FROM historico
    WHERE anterior IS NULL OR anterior <> (uf, cidade)
)
SELECT ROW_NUMBER() OVER (ORDER BY cliente_id, comprado_em) AS cliente_sk,
       cliente_id, uf, cidade,
       comprado_em AS valido_de,
       LEAD(comprado_em) OVER (PARTITION BY cliente_id ORDER BY comprado_em) AS valido_ate,
       valido_ate IS NULL AS atual
FROM mudancas;

CREATE OR REPLACE TABLE gold.dim_produto AS
SELECT ROW_NUMBER() OVER (ORDER BY produto_id) AS produto_sk, produto_id, categoria, peso_g FROM silver.produtos;

CREATE OR REPLACE TABLE gold.dim_vendedor AS
SELECT ROW_NUMBER() OVER (ORDER BY seller_id) AS vendedor_sk, seller_id AS vendedor_id, seller_state AS uf, seller_city AS cidade
FROM bronze.sellers;

CREATE OR REPLACE TABLE gold.fato_vendas AS
SELECT p.pedido_id, i.item_seq, p.comprado_em::DATE AS data,
       c.cliente_sk, pr.produto_sk, v.vendedor_sk,
       p.status, i.preco, i.frete,
       date_diff('day', p.comprado_em::DATE, p.entregue_em) AS dias_entrega,
       p.entregue_em > p.prometido_para AS atrasado,
       a.nota
FROM silver.itens i
JOIN silver.pedidos p USING (pedido_id)
JOIN bronze.customers bc ON bc.customer_id = p.cliente_pedido_id
JOIN gold.dim_cliente c ON c.cliente_id = bc.customer_unique_id
                       AND p.comprado_em >= c.valido_de
                       AND (c.valido_ate IS NULL OR p.comprado_em < c.valido_ate)
JOIN gold.dim_produto pr USING (produto_id)
JOIN gold.dim_vendedor v USING (vendedor_id)
LEFT JOIN silver.avaliacoes a USING (pedido_id);
