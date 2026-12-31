"""Preço de gasolina e etanol nos postos brasileiros (ANP, jan/2025 a nov/2026)."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

AQUI = Path(__file__).parent
RAIZ = AQUI.parent
plt.style.use(RAIZ / "estilo.mplstyle")
IMG = AQUI / "imagens"
IMG.mkdir(exist_ok=True)

# 1. Carga: decimal com vírgula, data brasileira e BOM no cabeçalho
bruto = pd.concat(
    pd.read_csv(a, sep=";", decimal=",", encoding="utf-8-sig", dtype={"CNPJ da Revenda": str},
                usecols=["Estado - Sigla", "Municipio", "CNPJ da Revenda", "Produto", "Data da Coleta",
                         "Valor de Venda", "Bandeira"])
    for a in sorted((RAIZ / "dados_brutos" / "anp").glob("*.csv"))
)
bruto.columns = ["uf", "municipio", "cnpj", "produto", "data", "preco", "bandeira"]

# 2. Limpeza
df = bruto.drop_duplicates()
df = df.assign(data=pd.to_datetime(df["data"], format="%d/%m/%Y"),
               preco=pd.to_numeric(df["preco"], errors="coerce"),
               cnpj=df["cnpj"].str.strip())
df = df[df["preco"].between(2, 12) & df["produto"].isin(["GASOLINA", "ETANOL"])]
df["mes"] = df["data"].dt.to_period("M").dt.to_timestamp()
print(f"linhas brutas {len(bruto):,} | usadas {len(df):,} | postos {df['cnpj'].nunique():,} | "
      f"municípios {df['municipio'].nunique()} | {df['data'].min():%d/%m/%Y} a {df['data'].max():%d/%m/%Y}")

# 3. Evolução mensal: mediana, que resiste a preço digitado errado
mensal = df.pivot_table(index="mes", columns="produto", values="preco", aggfunc="median").asfreq("MS")
print(mensal.round(2).to_string())
fig, ax = plt.subplots(figsize=(9, 4))
for prod, cor in [("GASOLINA", "#257de0"), ("ETANOL", "#f47230")]:
    ax.plot(mensal.index, mensal[prod], color=cor, marker="o", ms=4)
    ax.annotate(f"{prod.capitalize()}\nR$ {mensal[prod].iloc[-1]:.2f}".replace(".", ","),
                (mensal.index[-1], mensal[prod].iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center")
ax.set(title="Preço mediano por litro nos postos pesquisados", ylabel="R$ por litro", ylim=(0, None))
fig.savefig(IMG / "evolucao.png")

# 4. Etanol compensa? Regra prática: etanol abaixo de 70% do preço da gasolina, no mesmo posto e dia
par = df.pivot_table(index=["uf", "municipio", "cnpj", "data"], columns="produto", values="preco").dropna()
par["razao"] = par["ETANOL"] / par["GASOLINA"]
ult = par[par.index.get_level_values("data") >= df["data"].max() - pd.Timedelta(days=90)]
uf = ult.groupby("uf").agg(razao=("razao", "median"), compensa_pct=("razao", lambda s: 100 * (s < 0.7).mean()),
                           pares=("razao", "size")).sort_values("razao")
uf.round(3).to_csv(AQUI / "etanol_por_uf.csv")
print(uf.round(2).to_string())
fig, ax = plt.subplots(figsize=(8, 7))
ax.barh(uf.index[::-1], uf["razao"][::-1], height=.65,
        color=["#257de0" if r < .7 else "#c4c4c4" for r in uf["razao"][::-1]])
ax.axvline(.7, color="#191919", lw=1)
ax.annotate("70%", (.7, len(uf) - .4), ha="center", va="bottom", color="#191919")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.grid(axis="y", visible=False)
ax.set_title("Etanol ÷ gasolina, mediana dos últimos 90 dias\n(azul: etanol compensa pela regra dos 70%)", pad=18)
fig.savefig(IMG / "etanol_compensa.png")

# 5. Quanto dá para economizar pesquisando na mesma cidade e no mesmo mês?
gas = df[(df["produto"] == "GASOLINA") & (df["mes"] == df["mes"].max())]
cid = gas.groupby(["uf", "municipio"]).agg(postos=("cnpj", "nunique"), p10=("preco", lambda s: s.quantile(.1)),
                                           p90=("preco", lambda s: s.quantile(.9)))
cid = cid[cid["postos"] >= 20].assign(economia_tanque_50l=lambda d: 50 * (d["p90"] - d["p10"]))
cid = cid.sort_values("economia_tanque_50l", ascending=False)
cid.round(2).to_csv(AQUI / "dispersao_por_cidade.csv")
print(cid.head(10).round(2).to_string(), "\nmediana das cidades:", round(cid["economia_tanque_50l"].median(), 2), len(cid))

# 6. Bandeira custa mais? Compara dentro da mesma cidade e mês, para não confundir com região
gas = df[df["produto"] == "GASOLINA"].copy()
gas["dif"] = gas["preco"] - gas.groupby(["municipio", "uf", "mes"])["preco"].transform("median")
top = gas["bandeira"].value_counts().head(5).index
print(gas[gas["bandeira"].isin(top)].groupby("bandeira")["dif"].agg(["mean", "size"]).round(3).to_string())
