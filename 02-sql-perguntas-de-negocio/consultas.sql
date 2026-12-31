-- Q1: Como evoluíram receita, pedidos e ticket médio por mês?
-- Receita = preço dos itens de pedidos entregues (sem frete).
SELECT date_trunc('month', p.order_purchase_timestamp)::DATE AS mes,
       COUNT(DISTINCT p.order_id)                            AS pedidos,
       ROUND(SUM(i.price), 2)                                AS receita,
       ROUND(SUM(i.price) / COUNT(DISTINCT p.order_id), 2)   AS ticket_medio
FROM orders p
JOIN order_items i USING (order_id)
WHERE p.order_status = 'delivered'
GROUP BY mes
ORDER BY mes;

-- Q2: Quais categorias concentram a receita (Pareto)?
WITH receita AS (
    SELECT COALESCE(pr.product_category_name, 'sem_categoria') AS categoria,
           SUM(i.price) AS receita
    FROM order_items i
    JOIN orders p USING (order_id)
    JOIN products pr USING (product_id)
    WHERE p.order_status = 'delivered'
    GROUP BY categoria
)
SELECT RANK() OVER (ORDER BY receita DESC)                    AS posicao,
       categoria,
       ROUND(receita, 2)                                      AS receita,
       ROUND(100 * receita / SUM(receita) OVER (), 1)         AS pct,
       ROUND(100 * SUM(receita) OVER (ORDER BY receita DESC)
                 / SUM(receita) OVER (), 1)                   AS pct_acumulado
FROM receita
ORDER BY posicao
LIMIT 20;

-- Q3: Qual estado compra mais e quanto paga de frete em relação ao produto?
SELECT c.customer_state                                       AS uf,
       COUNT(DISTINCT p.order_id)                             AS pedidos,
       ROUND(SUM(i.price), 2)                                 AS receita,
       ROUND(100 * SUM(i.freight_value) / SUM(i.price), 1)    AS frete_pct_receita
FROM orders p
JOIN customers c USING (customer_id)
JOIN order_items i USING (order_id)
WHERE p.order_status = 'delivered'
GROUP BY uf
ORDER BY receita DESC;

-- Q4: Qual o percentual de entregas atrasadas e o prazo médio por UF?
-- Só UFs com 300 entregas ou mais, para não comparar amostras pequenas.
SELECT c.customer_state AS uf,
       COUNT(*)         AS entregas,
       ROUND(AVG(date_diff('day', p.order_purchase_timestamp, p.order_delivered_customer_date)), 1) AS dias_medios,
       ROUND(100 * AVG((p.order_delivered_customer_date::DATE > p.order_estimated_delivery_date::DATE)::INT), 1) AS pct_atraso
FROM orders p
JOIN customers c USING (customer_id)
WHERE p.order_status = 'delivered' AND p.order_delivered_customer_date IS NOT NULL
GROUP BY uf
HAVING COUNT(*) >= 300
ORDER BY pct_atraso DESC;

-- Q5: O atraso derruba a avaliação do cliente?
-- Um pedido pode ter mais de uma avaliação: usa-se a média por pedido.
WITH nota AS (
    SELECT order_id, AVG(review_score) AS nota FROM order_reviews GROUP BY order_id
)
SELECT CASE
           WHEN atraso <= 0 THEN '1. no prazo'
           WHEN atraso <= 3 THEN '2. 1 a 3 dias'
           WHEN atraso <= 7 THEN '3. 4 a 7 dias'
           ELSE '4. mais de 7 dias'
       END                                              AS atraso,
       COUNT(*)                                         AS pedidos,
       ROUND(AVG(nota), 2)                              AS nota_media,
       ROUND(100 * AVG((nota <= 2)::INT), 1)            AS pct_nota_ruim
FROM (
    SELECT order_id,
           date_diff('day', order_estimated_delivery_date::DATE, order_delivered_customer_date::DATE) AS atraso
    FROM orders
    WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
) e
JOIN nota USING (order_id)
GROUP BY 1
ORDER BY 1;

-- Q6: Como os clientes pagam e em quantas parcelas no cartão?
SELECT payment_type                                                          AS forma,
       COUNT(DISTINCT order_id)                                              AS pedidos,
       ROUND(SUM(payment_value), 2)                                          AS valor,
       ROUND(100 * SUM(payment_value) / SUM(SUM(payment_value)) OVER (), 1)  AS pct_valor,
       ROUND(AVG(payment_installments), 1)                                   AS parcelas_media
FROM order_payments
WHERE payment_value > 0
GROUP BY forma
ORDER BY valor DESC;

-- Q7: Quantos clientes voltam a comprar?
-- customer_id muda a cada pedido; quem identifica a pessoa é customer_unique_id.
WITH compras AS (
    SELECT c.customer_unique_id, COUNT(*) AS pedidos
    FROM orders p JOIN customers c USING (customer_id)
    WHERE p.order_status = 'delivered'
    GROUP BY 1
)
SELECT LEAST(pedidos, 4)                                  AS pedidos_4_ou_mais,
       COUNT(*)                                           AS clientes,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)   AS pct
FROM compras
GROUP BY 1
ORDER BY 1;

-- Q8: Qual o crescimento mês a mês da receita em 2018?
WITH mensal AS (
    SELECT date_trunc('month', p.order_purchase_timestamp)::DATE AS mes, SUM(i.price) AS receita
    FROM orders p JOIN order_items i USING (order_id)
    WHERE p.order_status = 'delivered'
    GROUP BY 1
), variacao AS (
    SELECT mes, receita, LAG(receita) OVER (ORDER BY mes) AS anterior FROM mensal
)
SELECT mes, ROUND(receita, 2) AS receita,
       ROUND(100 * (receita / anterior - 1), 1) AS variacao_pct
FROM variacao
WHERE mes >= DATE '2018-01-01'
ORDER BY mes;

-- Q9: Quem é o vendedor nº 1 de cada uma das 5 maiores UFs de origem?
WITH vendedor AS (
    SELECT s.seller_state AS uf, i.seller_id, SUM(i.price) AS receita
    FROM order_items i
    JOIN orders p USING (order_id)
    JOIN sellers s USING (seller_id)
    WHERE p.order_status = 'delivered'
    GROUP BY 1, 2
), total_uf AS (
    SELECT uf, SUM(receita) AS receita_uf FROM vendedor GROUP BY uf ORDER BY receita_uf DESC LIMIT 5
)
SELECT v.uf, LEFT(v.seller_id, 8) AS vendedor, ROUND(v.receita, 2) AS receita,
       ROUND(100 * v.receita / t.receita_uf, 1) AS pct_da_uf
FROM vendedor v JOIN total_uf t USING (uf)
QUALIFY ROW_NUMBER() OVER (PARTITION BY v.uf ORDER BY v.receita DESC) = 1
ORDER BY t.receita_uf DESC;

-- Q10: Em que dia da semana e período se vende mais?
SELECT CASE isodow(order_purchase_timestamp)
           WHEN 1 THEN '1-seg' WHEN 2 THEN '2-ter' WHEN 3 THEN '3-qua' WHEN 4 THEN '4-qui'
           WHEN 5 THEN '5-sex' WHEN 6 THEN '6-sáb' ELSE '7-dom' END              AS dia,
       COUNT(*) FILTER (WHERE hour(order_purchase_timestamp) < 6)               AS madrugada,
       COUNT(*) FILTER (WHERE hour(order_purchase_timestamp) BETWEEN 6 AND 11)  AS manha,
       COUNT(*) FILTER (WHERE hour(order_purchase_timestamp) BETWEEN 12 AND 17) AS tarde,
       COUNT(*) FILTER (WHERE hour(order_purchase_timestamp) >= 18)             AS noite,
       COUNT(*)                                                                 AS total
FROM orders
GROUP BY dia
ORDER BY dia;
