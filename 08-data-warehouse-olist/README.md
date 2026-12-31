# 08. Data warehouse com camadas, testes e BI seguro

**Pergunta:** como entregar números em que a diretoria possa confiar, e cada gerente ver só a sua região?

![Painel](imagens/painel.png)

## Arquitetura

```
CSV -> bronze (cópia fiel) -> silver (limpeza e quarentena) -> gold (estrela) -> testes -> Parquet -> Power BI
```

Se um teste falha, a gold **não é publicada** e o painel continua com a última versão boa.

## Destaques

- **SCD tipo 2 em `dim_cliente`:** 122 clientes mudaram de cidade entre compras. Cada venda fica na cidade em que o cliente estava na época.
- **9 testes de qualidade**, incluindo conciliação ao centavo com a origem. O `pytest` corrompe a base de propósito e confirma que os testes acusam o erro.
- **Quarentena:** 8 pedidos "entregues" sem data de entrega ficam registrados.
- **Grupo de cálculo em DAX:** mês anterior, ano anterior, acumulado e variação anual servem a qualquer medida, sem criar quatro versões de cada uma.
- **Segurança por linha dinâmica:** o papel `Gerente regional` filtra pelo e-mail de quem entra. Quem não está na tabela `Acesso` não vê nada.

## Decisões

- O fato tem grão de item, então a nota média é calculada por pedido. Sem isso, um pedido de 5 itens pesaria 5 vezes.
- Aqui entram todos os status de pedido; no [projeto 01](../01-dashboard-vendas-powerbi), só os entregues. Por isso a receita difere: R$ 13,6 milhões contra R$ 13,2 milhões.
- DuckDB no lugar de um banco na nuvem: a base cabe na memória e roda em segundos. Acima de dezenas de GB, o mesmo desenho iria para BigQuery ou Fabric.

**Rodar:** `python pipeline.py`. **Testes:** `python -m pytest`. **Abrir:** `DWOlist.pbip`, com `PastaDados` apontando para `gold`.
