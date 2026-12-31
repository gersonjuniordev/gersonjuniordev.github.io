# 05. Radar de vagas de dados

**Pergunta:** o que as empresas brasileiras pedem hoje a um analista de dados?

![Demanda](imagens/demanda.png)

## Resultados (203 vagas de 155 empresas, coleta de 31/12/2026)

| Competência | Geral | Júnior (13 vagas) | Pleno (52) | Sênior (58) |
|---|---|---|---|---|
| SQL | 73% | 77% | 77% | 83% |
| Power BI | 66% | 92% | 64% | 62% |
| Python | 55% | 69% | 50% | 66% |
| Estatística | 52% | 39% | 56% | 59% |
| Excel | 42% | 39% | 50% | 24% |
| Modelagem de dados | 32% | 46% | 35% | 29% |
| DAX | 17% | 15% | 15% | 22% |
| BigQuery | 10% | 15% | 14% | 7% |

- **SQL e Power BI são a base** em todos os níveis.
- **Estatística e teste A/B crescem com a senioridade**; Excel perde espaço no sênior.
- Só 8% das vagas são remotas; metade é híbrida.

Outras pesquisas têm a mesma ordem no topo, com percentuais diferentes: [365 Data Science](https://365datascience.com/career-advice/the-data-analyst-job-market/) achou SQL em 53%, Python em 31% e Power BI em 29% de 855 vagas nos EUA.

## Como foi feito

1. `extrair.py` consulta a busca pública da Gupy, uma requisição por segundo.
2. `transformar.py` remove duplicadas, vagas com mais de 6 meses e títulos fora da área, e classifica nível e ferramentas por expressão regular.
3. `demanda.sql` calcula os percentuais.

**Limites:** são 13 vagas júnior, então cada uma vale 8 pontos: leia essa coluna como indício. O nível vem do título, e 47 vagas não o informam. A Gupy não representa todo o mercado. Os textos das vagas não são publicados aqui.

**Rodar:** `python extrair.py`, depois `python transformar.py`. **Testes:** `python -m pytest`
