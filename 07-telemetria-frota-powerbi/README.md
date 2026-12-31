# 07. Telemetria e segurança de frota pesada

> **Dados fictícios.** `gerar_dados.py` cria a operação inteira, com padrões plantados de propósito. Nada vem de empresa real.

**Pergunta:** quando, onde e com quem estão os riscos de fadiga, distração e celular?

![Segurança](imagens/seguranca.png)
![Operação](imagens/operacao.png)

## O que o painel revela

- **Fadiga é um problema da madrugada:** 10,9 eventos por mil horas no turno C, contra 4,6 no A, com pico entre 2h e 4h.
- **6 dos 120 operadores** têm mais que o dobro da taxa da frota. A ação é individual, não coletiva.
- O uso de celular caiu 56% após o treinamento de julho; fadiga e distração quase não mudaram.

## Decisões de modelagem

- **Taxa por mil horas, não contagem.** Um turno com mais horas teria mais eventos sem ser mais perigoso.
- **Falso positivo fora da taxa** e com indicador próprio (17,5%), para cobrar a qualidade do sensor.
- **Dois fatos** (`Eventos` e `Jornadas`) ligados às mesmas quatro dimensões.
- **DAX:** média móvel com `DATESINPERIOD`, que só aparece com a janela completa, e operadores críticos comparados à taxa da frota com `ALL`.

**Limite:** antes e depois sem grupo de controle não prova que o treinamento causou a queda.

**Abrir:** `python gerar_dados.py` recria os CSVs. Depois, `TelemetriaFrota.pbip`, com `PastaDados` apontando para `dados`.
