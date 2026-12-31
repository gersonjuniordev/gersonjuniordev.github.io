"""Executa o SQL do BigQuery sem conta no Google Cloud: o sqlglot traduz para DuckDB e a lógica roda igual."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
import sqlglot

AQUI = Path(__file__).parent
BRUTOS = AQUI.parent / "dados_brutos"
CACHE = BRUTOS / "online_retail.parquet"


def preparar_bruto() -> pd.DataFrame:
    """As duas abas do Excel repetem 1 a 9/dez/2010: fica só a versão da segunda aba."""
    if CACHE.exists():
        return pd.read_parquet(CACHE)
    abas = list(pd.read_excel(BRUTOS / "online_retail_II.xlsx", sheet_name=None,
                              dtype={"Invoice": str, "StockCode": str, "Description": str}).values())
    abas[0] = abas[0][abas[0]["InvoiceDate"] < abas[1]["InvoiceDate"].min()]
    df = pd.concat(abas, ignore_index=True)
    df.columns = ["invoice", "stock_code", "description", "quantity", "invoice_date", "price", "customer_id", "country"]
    df.to_parquet(CACHE)
    return df


def executar(bruto: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.register("bruto_df", bruto)
    con.execute("CREATE SCHEMA varejo; CREATE TABLE varejo.bruto AS SELECT * FROM bruto_df")
    for arq in sorted((AQUI / "sql").glob("*.sql")):
        for comando in sqlglot.transpile(arq.read_text(encoding="utf-8"), read="bigquery", write="duckdb"):
            con.execute(comando)
    return con


if __name__ == "__main__":
    con = executar(preparar_bruto())
    print(con.execute("SELECT COUNT(*) linhas, COUNT(DISTINCT cliente_id) clientes, SUM(receita) receita, MIN(data_compra) de, MAX(data_compra) ate FROM varejo.vendas").df().to_string())
    print(con.execute("SELECT COUNT(*) brutas, COUNT(*) FILTER (customer_id IS NULL) sem_cliente, COUNT(*) FILTER (starts_with(invoice,'C')) canceladas FROM varejo.bruto").df().to_string())
    seg = con.execute("SELECT * FROM varejo.resumo_segmentos ORDER BY receita DESC").df()
    seg.to_csv(AQUI / "segmentos_rfm.csv", index=False)
    print(seg.to_string())

    ret = con.execute("SELECT * FROM varejo.cohort WHERE mes_n <= 12").df()
    m = ret.pivot(index="cohort", columns="mes_n", values="retencao_pct")
    m = m[m[1].notna()]
    m.to_csv(AQUI / "retencao_cohort.csv")
    # média ponderada pelo tamanho do cohort, só com cohorts que já completaram o mês N
    tam = ret[ret["mes_n"] == 0].set_index("cohort")["clientes"].reindex(m.index)
    print({n: round(float((m[n] * tam)[m[n].notna()].sum() / tam[m[n].notna()].sum()), 1) for n in (1, 3, 6, 12)})
    print("melhor cohort no mês 1:", m[1].idxmax(), m[1].max(), "| pior:", m[1].idxmin(), m[1].min())

    plt.style.use(AQUI.parent / "estilo.mplstyle")
    fig, ax = plt.subplots(figsize=(10, 7.5))
    dados = m[range(1, 13)]
    ax.imshow(dados, cmap="Blues", vmin=0, vmax=60, aspect="auto")
    for i, linha in enumerate(dados.to_numpy()):
        for j, v in enumerate(linha):
            if v == v:
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", color="white" if v > 35 else "#191919", fontsize=8.5)
    ax.set_xticks(range(12), range(1, 13))
    ax.set_yticks(range(len(m)), [f"{pd.Timestamp(c):%m/%Y} ({t:,})".replace(",", ".") for c, t in zip(m.index, tam)])
    ax.grid(False)
    ax.spines[:].set_visible(False)
    ax.set(title="% dos clientes que voltaram a comprar, por mês após a 1ª compra", xlabel="Meses após a 1ª compra",
           ylabel="Mês da 1ª compra (clientes)")
    (AQUI / "imagens").mkdir(exist_ok=True)
    fig.savefig(AQUI / "imagens" / "cohort.png")
