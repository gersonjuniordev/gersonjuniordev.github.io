# 09. Teste A/B de e-mail marketing

**Pergunta:** vale enviar e-mail? Qual versão, e para quem?

![Efeito](imagens/efeito.png)

## Decisão

**Enviar a campanha masculina como padrão.** Em duas semanas, ela gera US$ 0,77 a mais por cliente que não enviar nada (IC 95%: 0,49 a 1,05), e a conversão vai de 0,57% para 1,25%.

A exceção é quem só compra moda feminina: ali as duas versões empatam em visitas (+7,1 e +7,4 pontos), então a feminina pode ser usada.

## Como a conclusão foi protegida

1. **Sorteio conferido:** grupos do mesmo tamanho (p = 0,90) e com o mesmo perfil antes do teste.
2. **Poder:** a amostra de 64 mil detecta diferenças de conversão a partir de 0,25 ponto.
3. **Seis comparações, com correção de Holm:** todas continuam significativas.
4. **Gasto com 99% de zeros:** o bootstrap confirma o intervalo do teste t.
5. **Comparação direta:** a versão masculina supera a feminina em gasto (p = 0,03). É evidência moderada, mais fraca que a de "enviar contra não enviar".

**Limites:** o resultado cobre duas semanas e não mede descadastro nem margem. A análise por perfil é exploratória e usa visitas, pois faltam conversões para fatiar.

**Rodar:** `python analise.py`
