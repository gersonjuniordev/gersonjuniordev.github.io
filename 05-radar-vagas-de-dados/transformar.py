"""Transform + análise: lê a coleta mais recente, classifica cada vaga e conta as ferramentas pedidas por nível."""
import re
import unicodedata
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

AQUI = Path(__file__).parent
RAIZ = AQUI.parent

FERRAMENTAS = {
    "SQL": r"\bsql\b|\bmysql\b|postgres|\bt-sql\b|pl/?sql",
    "Power BI": r"power ?bi",
    "Excel": r"\bexcel\b",
    "Python": r"\bpython\b",
    "ETL/ELT": r"\betl\b|\belt\b|pipelines? de dados|data pipeline",
    "Modelagem de dados": r"modelagem (de dados|dimensional)|star schema|data warehouse|\bdw\b",
    "Estatística": r"estatistic",
    "DAX": r"\bdax\b",
    "Power Query": r"power ?query",
    "Tableau": r"\btableau\b",
    "Looker": r"\blooker\b|data studio",
    "BigQuery": r"big ?query",
    "GCP": r"\bgcp\b|google cloud",
    "AWS": r"\baws\b|redshift|athena",
    "Azure/Fabric": r"\bazure\b|microsoft fabric|synapse",
    "Databricks/Spark": r"databricks|spark",
    "Governança": r"governanca",
    "Teste A/B": r"testes? a/?b|experimentacao",
    "IA generativa": r"ia generativa|generative ai|\bllms?\b|copilot|chatgpt",
}
NIVEIS = [  # a ordem decide quando o título cita mais de um nível
    ("Estágio", r"\bestagi|\btrainee|\baprendiz"),
    ("Liderança/Especialista", r"coordenador|coordenacao|gerente|\bhead\b|especialista|\blead\b|\blider\b"),
    ("Sênior", r"\bsenior|\bsr\b|\biii\b"),
    ("Pleno", r"\bpleno|\bpl\b|\bii\b"),
    ("Júnior", r"\bjunior|\bjr\b|\bi\b"),
]
RELEVANTE = r"dados|\bdata\b|\bbi\b|business intelligence|analytics|power bi"
FORA = r"privacidade|protecao de dados|lgpd|executivo\(?a?\)? de vendas|centro de dados|data ?center|digitador|entrada de dados"


def normalizar(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def nivel(titulo: str) -> str:
    t = normalizar(titulo)
    return next((n for n, rx in NIVEIS if re.search(rx, t)), "Não informado")


def relevante(titulo: str) -> bool:
    t = normalizar(titulo)
    return bool(re.search(RELEVANTE, t)) and not re.search(FORA, t)


def ferramentas(texto: str) -> list[str]:
    t = normalizar(texto)
    return [f for f, rx in FERRAMENTAS.items() if re.search(rx, t)]


def main():
    arq = max((RAIZ / "dados_brutos" / "vagas").glob("*.json"))
    coleta = pd.Timestamp(arq.stem, tz="UTC")
    v = pd.read_json(arq)
    v["publicada"] = pd.to_datetime(v["publishedDate"], utc=True, format="ISO8601")
    total = len(v)
    v = v[v["name"].map(relevante) & (v["publicada"] >= coleta - pd.DateOffset(months=6))]
    v = v.drop_duplicates(["name", "careerPageName", "description"])
    vagas = pd.DataFrame({"id": v["id"], "titulo": v["name"], "empresa": v["careerPageName"], "uf": v["state"],
                          "modelo": v["workplaceType"], "publicada": v["publicada"].dt.date,
                          "nivel": v["name"].map(nivel)})
    pedidos = pd.DataFrame([(i, f) for i, t in zip(v["id"], v["name"] + " " + v["description"].fillna(""))
                            for f in ferramentas(t)], columns=["id", "ferramenta"])
    print(f"coletadas {total} | analisadas {len(vagas)} | empresas {vagas['empresa'].nunique()} | "
          f"sem nenhuma ferramenta citada {len(set(vagas['id']) - set(pedidos['id']))}")

    con = duckdb.connect()
    con.register("vagas", vagas)
    con.register("pedidos", pedidos)
    res = con.execute((AQUI / "demanda.sql").read_text(encoding="utf-8")).df()
    res.to_csv(AQUI / "demanda_por_nivel.csv", index=False)
    print(res.to_string())
    print(vagas["nivel"].value_counts().to_string(), "\n", vagas["modelo"].value_counts(normalize=True).round(2).to_string())

    plt.style.use(RAIZ / "estilo.mplstyle")
    d = res.sort_values("pct_geral")
    fig, ax = plt.subplots(figsize=(8, 6.5))
    ax.barh(d["ferramenta"], d["pct_geral"], height=.65)
    for y, p in enumerate(d["pct_geral"]):
        ax.text(p + .6, y, f"{p:.0f}%", va="center", color="#191919")
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0f}%")
    ax.set_title(f"% das vagas que citam cada competência\n{len(vagas)} vagas de dados na Gupy, coleta de {coleta:%d/%m/%Y}")
    (AQUI / "imagens").mkdir(exist_ok=True)
    fig.savefig(AQUI / "imagens" / "demanda.png")


if __name__ == "__main__":
    main()
