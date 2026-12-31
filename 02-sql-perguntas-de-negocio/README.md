# 02. Dez perguntas de negócio em SQL

**Pergunta:** o que um gestor de marketplace consegue decidir só com SQL?

As consultas estão em [consultas.sql](consultas.sql) e as respostas em [resultados.md](resultados.md).

## Principais respostas

| Pergunta | Resposta |
|---|---|
| Clientes voltam? | Não: **97% compraram uma única vez**. |
| Onde está a receita? | 18 categorias somam 81%; `beleza_saude` lidera, com 9,3%. |
| Atraso pesa na nota? | Com 4 a 7 dias de atraso, 68% dão nota 1 ou 2, contra 9% no prazo. |
| Quem paga mais frete? | Roraima: 28% do valor do produto. São Paulo: 14%. |
| Como pagam? | Cartão responde por 78% do valor, em 3,5 parcelas na média. |

## Técnicas

`JOIN`, CTE, `HAVING`, `FILTER`, `QUALIFY` e janelas (`LAG`, `RANK`, `ROW_NUMBER`, soma acumulada).

Duas armadilhas da base, tratadas nas consultas:
- `customer_id` muda a cada pedido. Contar recompra por ele daria zero; o certo é `customer_unique_id`.
- Alguns pedidos têm mais de uma avaliação. Sem agregar antes do `JOIN`, eles contariam em dobro.

**Rodar:** `python executar.py`
