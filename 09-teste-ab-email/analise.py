"""Teste A/B/n de e-mail marketing (Hillstrom, 64 mil clientes): qual campanha enviar e para quem?"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import confint_proportions_2indep, proportion_effectsize, proportions_ztest
import statsmodels.formula.api as smf

AQUI = Path(__file__).parent
plt.style.use(AQUI.parent / "estilo.mplstyle")
ALFA = 0.05
CTRL = "No E-Mail"
NOMES = {"Mens E-Mail": "E-mail masculino", "Womens E-Mail": "E-mail feminino"}

df = pd.read_csv(AQUI.parent / "dados_brutos" / "hillstrom.csv")

print("1. O SORTEIO FOI JUSTO?")
n = df["segment"].value_counts()
print(n.to_string(), f"\nqui-quadrado de proporção da amostra: p = {stats.chisquare(n).pvalue:.3f}")
for col in ["recency", "history", "mens", "womens", "newbie"]:
    print(f"  {col:8s} p = {stats.f_oneway(*[g[col] for _, g in df.groupby('segment')]).pvalue:.3f}")

print("\n2. PODER: menor efeito detectável em conversão (80% de poder, alfa corrigido por 2 comparações)")
base = df.loc[df["segment"] == CTRL, "conversion"].mean()
h = NormalIndPower().solve_power(nobs1=n.min(), alpha=ALFA / 2, power=.8)
mde = np.sin(np.arcsin(np.sqrt(base)) + h / 2) ** 2 - base
print(f"  base {base:.3%} | efeito mínimo detectável +{mde * 100:.2f} p.p.")

print("\n3. EFEITO DE CADA CAMPANHA CONTRA O CONTROLE")
linhas = []
c = df[df["segment"] == CTRL]
for seg in NOMES:
    t = df[df["segment"] == seg]
    for m in ["visit", "conversion"]:
        lo, hi = confint_proportions_2indep(t[m].sum(), len(t), c[m].sum(), len(c), compare="diff")
        linhas.append((seg, m, c[m].mean(), t[m].mean(), t[m].mean() - c[m].mean(), lo, hi,
                       proportions_ztest([t[m].sum(), c[m].sum()], [len(t), len(c)])[1]))
    w = stats.ttest_ind(t["spend"], c["spend"], equal_var=False)
    ic = w.confidence_interval()
    linhas.append((seg, "spend", c["spend"].mean(), t["spend"].mean(), t["spend"].mean() - c["spend"].mean(), ic.low, ic.high, w.pvalue))
r = pd.DataFrame(linhas, columns=["campanha", "metrica", "controle", "teste", "efeito", "ic_inf", "ic_sup", "p"])
r["p_holm"] = multipletests(r["p"], method="holm")[1]
r["significativo"] = r["p_holm"] < ALFA
r.to_csv(AQUI / "resultado.csv", index=False, float_format="%.6f")
print(r.round(5).to_string())

print("\n4. ROBUSTEZ: gasto é 99% zeros com cauda longa. O bootstrap concorda com o teste t?")
rng = np.random.default_rng(42)
boot = {}
for seg in NOMES:
    a, b = df.loc[df["segment"] == seg, "spend"].to_numpy(), c["spend"].to_numpy()
    boot[seg] = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(2000)]
    print(f"  {seg:14s} IC 95% do gasto extra: {np.percentile(boot[seg], [2.5, 97.5]).round(3)}")
direto = stats.ttest_ind(df.loc[df["segment"] == "Mens E-Mail", "spend"], df.loc[df["segment"] == "Womens E-Mail", "spend"], equal_var=False)
print(f"  masculino x feminino, direto: p = {direto.pvalue:.3f} | IC {np.round(direto.confidence_interval(), 3)}")

print("\n5. O EFEITO MUDA POR PERFIL? (interação campanha x histórico de compra; visitas)")
df["perfil"] = np.select([(df["mens"] == 1) & (df["womens"] == 1), df["mens"] == 1], ["ambos", "só masculino"], "só feminino")
df["campanha"] = pd.Categorical(df["segment"], [CTRL, *NOMES])
cheio = smf.ols("visit ~ C(campanha) * C(perfil)", df).fit(cov_type="HC1")
termos = [p for p in cheio.params.index if ":" in p]
print(f"  teste conjunto da interação: p = {float(cheio.wald_test(' = 0, '.join(termos) + ' = 0', scalar=True).pvalue):.2e}")
perfil = df.pivot_table(index="perfil", columns="segment", values="visit", observed=True)
ganho = perfil[list(NOMES)].sub(perfil[CTRL], axis=0) * 100
print(ganho.round(2).to_string())

fig, eixos = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
for ax, (m, titulo, k) in zip(eixos, [("visit", "Visita ao site (p.p.)", 100), ("conversion", "Conversão (p.p.)", 100), ("spend", "Gasto por cliente (US$)", 1)]):
    s = r[r["metrica"] == m]
    y = np.arange(len(s))
    ax.errorbar(s["efeito"] * k, y, xerr=[(s["efeito"] - s["ic_inf"]) * k, (s["ic_sup"] - s["efeito"]) * k], fmt="o", ms=8, lw=2)
    for yi, e in zip(y, s["efeito"] * k):
        ax.annotate(f"+{e:.2f}".replace(".", ","), (e, yi), xytext=(0, 9), textcoords="offset points", ha="center", color="#191919")
    ax.axvline(0, color="#191919", lw=1)
    ax.set_yticks(y, [NOMES[x] for x in s["campanha"]])
    ax.set(title=titulo, ylim=(-.6, 1.6))
    ax.grid(axis="y", visible=False)
fig.suptitle("Ganho sobre quem não recebeu e-mail (IC de 95%)", x=.01, ha="left", color="#666666")
(AQUI / "imagens").mkdir(exist_ok=True)
fig.savefig(AQUI / "imagens" / "efeito.png")
