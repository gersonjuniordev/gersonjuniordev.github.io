-- Silver: tipos certos, chaves únicas e regras de limpeza explícitas. Uma linha rejeitada vai para a quarentena, não some.
CREATE SCHEMA IF NOT EXISTS silver;

CREATE OR REPLACE TABLE silver.pedidos AS
SELECT order_id AS pedido_id, customer_id AS cliente_pedido_id, order_status AS status,
       order_purchase_timestamp AS comprado_em,
       order_delivered_customer_date::DATE AS entregue_em,
       order_estimated_delivery_date::DATE AS prometido_para
FROM bronze.orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_purchase_timestamp DESC) = 1;

CREATE OR REPLACE TABLE silver.itens AS
SELECT order_id AS pedido_id, order_item_id AS item_seq, product_id AS produto_id, seller_id AS vendedor_id,
       price::DECIMAL(12,2) AS preco, freight_value::DECIMAL(12,2) AS frete
FROM bronze.order_items;

CREATE OR REPLACE TABLE silver.avaliacoes AS   -- fica a última avaliação de cada pedido
SELECT order_id AS pedido_id, review_score AS nota
FROM bronze.order_reviews
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC, review_id) = 1;

CREATE OR REPLACE TABLE silver.produtos AS
SELECT p.product_id AS produto_id,
       COALESCE(p.product_category_name, 'sem_categoria') AS categoria,
       p.product_weight_g AS peso_g
FROM bronze.products p;

CREATE OR REPLACE TABLE silver.quarentena AS
SELECT 'pedido entregue sem data de entrega' AS motivo, pedido_id FROM silver.pedidos WHERE status = 'delivered' AND entregue_em IS NULL
UNION ALL
SELECT 'entrega anterior à compra', pedido_id FROM silver.pedidos WHERE entregue_em < comprado_em::DATE
UNION ALL
SELECT 'pedido entregue sem item', p.pedido_id FROM silver.pedidos p ANTI JOIN silver.itens i USING (pedido_id) WHERE p.status = 'delivered';
