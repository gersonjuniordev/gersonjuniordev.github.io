"""Lê a visão pronta do banco e desenha o painel do README."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

AQUI = Path(__file__).parent
plt.style.use(AQUI.parent / "estilo.mplstyle")
with duckdb.connect(AQUI / "indicadores.duckdb", read_only=True) as con:
    d = con.execute("SELECT * FROM visao_mensal WHERE mes >= DATE '2016-01-01'").df()

fig, (a, b) = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
for col, nome, cor in [("selic_fim_mes", "Selic", "#257de0"), ("ipca_12m", "IPCA 12 meses", "#f47230")]:
    s = d.dropna(subset=[col])
    a.plot(s["mes"], s[col], color=cor, label=nome)
    a.annotate(f"{s[col].iloc[-1]:.1f}%".replace(".", ","), (s["mes"].iloc[-1], s[col].iloc[-1]), xytext=(6, 0),
               textcoords="offset points", va="center")
a.legend(loc="upper left", ncols=2)
a.set(title="Selic e inflação acumulada em 12 meses", ylabel="% ao ano")
s = d.dropna(subset=["juro_real_12m"])
b.plot(s["mes"], s["juro_real_12m"], color="#257de0")
b.axhline(0, color="#191919", lw=1)
b.set(title="Juro real (Selic descontada do IPCA de 12 meses)", ylabel="% ao ano")
(AQUI / "imagens").mkdir(exist_ok=True)
fig.savefig(AQUI / "imagens" / "juro_real.png")
print(d.tail(4).round(2).to_string())
print(s.loc[[s["juro_real_12m"].idxmin(), s["juro_real_12m"].idxmax()], ["mes", "juro_real_12m"]])
