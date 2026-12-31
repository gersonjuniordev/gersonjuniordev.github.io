# 01. Painel de vendas de um marketplace

**Pergunta:** como a receita evolui e o que está derrubando a avaliação dos clientes?

![Vendas](imagens/vendas.png)
![Entregas](imagens/entregas.png)

## Resultados (jan/2017 a ago/2018, pedidos entregues)

- R$ 13,2 milhões em 96.211 pedidos, com ticket médio de R$ 137.
- **O atraso é o problema da avaliação.** Pedido no prazo recebe nota 4,29; com mais de 7 dias de atraso, 1,70.
- O pior mês foi março/2018, com 19% de pedidos atrasados. Alagoas (21,5%) e Maranhão (17,5%) lideram o ranking.

**Recomendação:** rever o prazo prometido para o Nordeste antes de investir em aquisição. É correlação, não prova de causa: vale testar o novo prazo em uma UF primeiro.

## Como foi feito

- **Power Query:** lê os CSVs originais, trata datas vazias, junta cliente e avaliação e reduz a uma linha por pedido.
- **Modelo estrela:** fatos `Vendas` (item) e `Pedidos` (pedido), dimensões `Calendario`, `Estados` e `Produtos`. São dois fatos porque a nota pertence ao pedido: repetida por item, distorceria a média.
- **DAX:** `DATEADD`, `TOTALYTD`, `ALLSELECTED` e variação mensal que fica vazia no total, onde não faria sentido.

**Conferência:** receita, pedidos e frete batem com a mesma conta feita em SQL.

**Abrir:** `VendasOlist.pbip`, com `PastaDados` apontando para `dados_brutos\olist`.
