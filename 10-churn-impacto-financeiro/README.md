# 10. Churn: quem abordar para a retenção dar lucro

**Pergunta:** a empresa deve oferecer desconto a todos, a ninguém ou a quem?

![Lucro](imagens/lucro.png)

## Resultado na base de teste (2.113 clientes)

| Política | Abordados | Churn alcançado | Lucro |
|---|---|---|---|
| Abordar todos | 2.113 | 100% | **-US$ 46.568** |
| Risco acima de 50% | 472 | 56% | US$ 12.268 |
| Lucro esperado positivo | 542 | 57% | US$ 12.235 |

**O ganho vem de não abordar todo mundo.** As duas regras com modelo empatam; a de lucro esperado tem a vantagem de se ajustar sozinha quando o custo ou a eficácia da oferta mudam.

Se a oferta só convencer 10% dos clientes, nenhuma abordagem se paga. **Antes de escalar, a empresa precisa testar a eficácia real da oferta.**

| Eficácia da oferta | Abordados | Lucro com modelo | Lucro abordando todos |
|---|---|---|---|
| 10% | 0 | US$ 0 | -US$ 85.956 |
| 20% | 238 | US$ 1.954 | -US$ 66.262 |
| 30% | 542 | US$ 12.235 | -US$ 46.568 |
| 40% | 653 | US$ 25.608 | -US$ 26.874 |

## Modelo

- Regressão logística (AUC 0,844) empatou com gradient boosting (0,846) na validação cruzada. Ficou a mais simples de explicar.
- As probabilidades são calibradas, requisito para multiplicá-las por dinheiro: no quintil de maior risco, previu 65% e ocorreram 68%.
- Maior sinal de risco: contrato mensal, com 43% de churn contra 3% no contrato de dois anos.

**Limite principal:** custo da oferta (US$ 50), eficácia (30%), margem (40%) e 12 meses de retenção são **premissas**, não estão na base. Ficam no topo de `analise.py` para trocar pelos números reais.

**Rodar:** `python analise.py`. **Testes:** `python -m pytest`
