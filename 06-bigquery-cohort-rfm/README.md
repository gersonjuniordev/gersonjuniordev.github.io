# 06. Retenção por cohort e segmentação RFM no BigQuery

**Pergunta:** os clientes voltam? Em quem concentrar o investimento de relacionamento?

![Cohort](imagens/cohort.png)

## Resultados (5.878 clientes, £ 17,4 milhões, dez/2009 a dez/2011)

| Segmento | Clientes | Receita | Dias desde a última compra |
|---|---|---|---|
| Campeões | 25% | **69%** | 21 |
| Fiéis | 9% | 10% | 106 |
| Em risco | 6% | 6% | 344 |
| Novos ou promissores | 15% | 5% | 27 |
| Precisam de atenção | 11% | 3% | 109 |
| Perdidos | 34% | 7% | 442 |

- **23% voltam no mês seguinte** à primeira compra, e a taxa segue perto disso por um ano. Quem fica, fica.
- **"Em risco" é a melhor aposta:** 353 clientes que compravam muito (£ 3,1 mil cada) e sumiram há quase um ano.

## Técnicas de BigQuery

Tabela particionada por mês e clusterizada por cliente, para reduzir bytes lidos e custo; `SAFE_DIVIDE`, `DATE_DIFF`, `NTILE` com desempate, para o resultado ser sempre o mesmo.

## Rodar

- **Sem conta no Google:** `python executar_local.py`. O SQL do BigQuery é traduzido pelo sqlglot e executado no DuckDB.
- **No BigQuery:** crie o dataset `varejo`, carregue `dados_brutos/online_retail.parquet` (gerado pelo passo acima) em `varejo.bruto` e execute os arquivos de `sql/` em ordem.

**Limites:** a execução foi validada no DuckDB, não em um projeto do Google Cloud. O cohort de dez/2009 inclui clientes antigos, pois a base começa ali, e por isso parece reter mais. Dez/2011 vai só até o dia 9. Vendas sem cliente identificado (23% das linhas) ficam de fora.

**Testes:** `python -m pytest`
