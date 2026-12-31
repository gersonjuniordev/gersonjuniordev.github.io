-- Cada consulta devolve as linhas com problema. Zero linhas = passou. Um teste reprovado impede a publicação.
-- teste: chave do fato é única
SELECT pedido_id, item_seq FROM gold.fato_vendas GROUP BY ALL HAVING COUNT(*) > 1;
-- teste: nenhum item se perdeu ou duplicou entre bronze e gold
SELECT 1 WHERE (SELECT COUNT(*) FROM bronze.order_items) <> (SELECT COUNT(*) FROM gold.fato_vendas);
-- teste: receita da gold bate com a origem, ao centavo
SELECT 1 WHERE (SELECT SUM(price::DECIMAL(12,2)) FROM bronze.order_items) <> (SELECT SUM(preco) FROM gold.fato_vendas);
-- teste: cada cliente tem exatamente uma versão atual
SELECT cliente_id FROM gold.dim_cliente GROUP BY cliente_id HAVING COUNT(*) FILTER (atual) <> 1;
-- teste: vigências do cliente não se sobrepõem
SELECT cliente_id FROM (SELECT cliente_id, valido_ate, LEAD(valido_de) OVER (PARTITION BY cliente_id ORDER BY valido_de) AS prox FROM gold.dim_cliente) WHERE prox <> valido_ate;
-- teste: preço positivo e frete não negativo
SELECT pedido_id FROM gold.fato_vendas WHERE preco <= 0 OR frete < 0;
-- teste: nota entre 1 e 5
SELECT pedido_id FROM gold.fato_vendas WHERE nota NOT BETWEEN 1 AND 5;
-- teste: toda venda tem data na dimensão calendário
SELECT data FROM gold.fato_vendas ANTI JOIN gold.dim_data USING (data);
-- teste: quarentena abaixo de 0,1% dos pedidos
SELECT 1 WHERE (SELECT COUNT(*) FROM silver.quarentena) > 0.001 * (SELECT COUNT(*) FROM silver.pedidos);
