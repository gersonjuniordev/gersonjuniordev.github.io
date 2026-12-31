# Portfólio de Análise de Dados e BI

**Gerson José de Oliveira Junior** · SQL, Python, Power BI (DAX e Power Query), ETL e BigQuery

**[Ver o portfólio online](https://gersonjuniordev.github.io/)** · [LinkedIn](https://www.linkedin.com/in/gersonjuniordev/)

Dez projetos em nível crescente. Nove usam dados públicos reais; o de telemetria usa dados fictícios, e isso está avisado nele.

| # | Projeto | Nível | Ferramentas | O que ele mostra |
|---|---|---|---|---|
| 01 | [Painel de vendas](01-dashboard-vendas-powerbi) | Júnior | Power BI, Power Query, DAX | Atraso acima de 7 dias derruba a nota de 4,29 para 1,70 |
| 02 | [10 perguntas de negócio em SQL](02-sql-perguntas-de-negocio) | Júnior | SQL | 97% dos clientes compraram uma única vez |
| 03 | [Preço dos combustíveis](03-python-precos-combustiveis) | Júnior | Python, pandas | O etanol compensa em 10 das 27 UFs |
| 04 | [ETL do Banco Central](04-etl-indicadores-banco-central) | Pleno | Python, API, SQL, testes | Juro real foi de -4,4% (jul/2021) a 10,8% (fev/2026) |
| 05 | [Radar de vagas de dados](05-radar-vagas-de-dados) | Pleno | ETL, Python, SQL | SQL aparece em 73% das vagas; Power BI, em 66% |
| 06 | [Cohort e RFM](06-bigquery-cohort-rfm) | Pleno | BigQuery SQL | 25% dos clientes geram 69% da receita |
| 07 | [Telemetria de frota](07-telemetria-frota-powerbi) | Pleno | Power BI, DAX, Power Query | Fadiga é 2,4 vezes maior à noite que de manhã |
| 08 | [Data warehouse](08-data-warehouse-olist) | Sênior | SQL, Python, Power BI, RLS | Camadas bronze, silver e gold com 9 testes de qualidade |
| 09 | [Teste A/B de e-mail](09-teste-ab-email) | Sênior | Python, estatística | A campanha masculina rende US$ 0,77 a mais por cliente |
| 10 | [Churn e lucro](10-churn-impacto-financeiro) | Sênior | Python, machine learning | Abordar todos dá prejuízo; mirar 26% da base dá lucro |

![Painel do data warehouse](08-data-warehouse-olist/imagens/painel.png)

## Como rodar

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python baixar_dados.py      # cerca de 300 MB, vão para dados_brutos/
.venv\Scripts\python -m pytest            # todos os testes
```

Cada pasta tem um README com o comando do projeto. Para os painéis, abra o arquivo `.pbip` no Power BI Desktop, ajuste o parâmetro `PastaDados` em **Transformar dados > Editar parâmetros** e clique em **Atualizar**.

## Fontes

[Olist](https://github.com/olist/work-at-olist-data) · [ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis) · [Banco Central, SGS](https://www3.bcb.gov.br/sgspub/) · [Online Retail II, UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [Hillstrom](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) · [Telco Churn, IBM](https://github.com/IBM/telco-customer-churn-on-icp4d) · [Gupy](https://portal.gupy.io)
