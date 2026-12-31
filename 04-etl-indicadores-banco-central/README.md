# 04. ETL incremental de indicadores do Banco Central

**Pergunta:** qual é o juro real do Brasil, atualizado sem trabalho manual?

![Juro real](imagens/juro_real.png)

## Resultado

O juro real saiu de **-4,4% ao ano em julho/2021 para 10,8% em fevereiro/2026**. Em novembro/2026 estava em 8,5%, com Selic de 13,75% e IPCA de 4,8% em 12 meses.

## Arquitetura

```
API do BCB (5 séries) -> etl.py -> DuckDB (dim_serie, fato_indicador, log_carga) -> visao_mensal -> CSV para o BI
```

- **Incremental:** a primeira carga traz 7.820 linhas. As próximas leem só os últimos 90 dias, para pegar revisões do BCB.
- **Idempotente:** rodar duas vezes não duplica nada, graças à chave primária com upsert.
- **Resistente:** repete a chamada em caso de falha e fatia a busca, porque a API recusa janelas acima de 10 anos.
- **Cálculo correto:** a inflação de 12 meses é composta, não somada, e só aparece com a janela completa. O juro real usa a equação de Fisher.

**Rodar:** `python etl.py` e depois `python grafico.py`. **Testes:** `python -m pytest`
