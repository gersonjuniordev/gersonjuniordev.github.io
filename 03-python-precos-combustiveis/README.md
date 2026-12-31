# 03. Preço dos combustíveis no Brasil

**Pergunta:** onde o etanol compensa e quanto se economiza pesquisando posto?

![Etanol por UF](imagens/etanol_compensa.png)

## Resultados (1,05 milhão de coletas da ANP, jan/2025 a nov/2026)

- **O etanol compensa em 10 UFs**, com Mato Grosso (60%) e São Paulo (62%) à frente. Em Minas Gerais, compensa em 89% das comparações. Rondônia está no limite: exatamente metade.
- **Pesquisar vale R$ 22 por tanque** de 50 litros na cidade mediana, entre um posto barato (percentil 10) e um caro (percentil 90). Em Barueri, chega a R$ 81.
- Posto sem bandeira cobra em média R$ 0,14 a menos por litro que Vibra, Ipiranga e Raízen, na mesma cidade e mês.

![Evolução](imagens/evolucao.png)

## Decisões de análise

- Etanol e gasolina são comparados **no mesmo posto e no mesmo dia**, não pela média do estado.
- Mediana em vez de média, porque há preço digitado errado.
- A regra dos 70% é uma aproximação; o consumo real varia por carro.

**Limites:** abril/2026 não estava na página da ANP e aparece como falha no gráfico. A pesquisa cobre 418 municípios, sem ponderar por volume vendido. O Amapá tem só 11 comparações.

**Rodar:** `python analise.py`
