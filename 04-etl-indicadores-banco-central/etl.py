"""ETL incremental: API do Banco Central (SGS) -> DuckDB -> visão mensal para BI.

Rodar de novo é seguro: cada execução recarrega só a janela recente (o BCB revisa valores) e faz upsert.
"""
import logging
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import duckdb
import requests

AQUI = Path(__file__).parent
BANCO = AQUI / "indicadores.duckdb"
API = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
INICIO = date(2015, 1, 1)
REVISAO = timedelta(days=90)
SERIES = {
    432: ("selic_meta", "% a.a.", "diaria"),
    433: ("ipca", "% no mês", "mensal"),
    1: ("dolar_venda", "R$", "diaria"),
    24369: ("desemprego", "%", "mensal"),
    21084: ("inadimplencia_pf", "%", "mensal"),
}
log = logging.getLogger("etl")


def extrair(codigo: int, ini: date, fim: date) -> list[dict]:
    """A API recusa janelas acima de 10 anos em séries diárias, então a busca é fatiada."""
    linhas = []
    while ini <= fim:
        ate = min(fim, date(ini.year + 9, 12, 31))
        for tentativa in range(4):
            r = requests.get(API.format(codigo=codigo), timeout=30,
                             params={"formato": "json", "dataInicial": f"{ini:%d/%m/%Y}", "dataFinal": f"{ate:%d/%m/%Y}"})
            if r.status_code == 404:  # sem dados na janela
                break
            if r.ok:
                linhas += r.json()
                break
            time.sleep(2 ** tentativa)
        else:
            r.raise_for_status()
        ini = ate + timedelta(days=1)
    return linhas


def transformar(codigo: int, linhas: list[dict]) -> list[tuple]:
    """Tipa, descarta vazios e remove datas repetidas."""
    limpo = {}
    for x in linhas:
        if x["valor"] not in ("", None):
            limpo[datetime.strptime(x["data"], "%d/%m/%Y").date()] = float(x["valor"])
    return [(codigo, d, v) for d, v in sorted(limpo.items())]


def criar_esquema(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS dim_serie (codigo INT PRIMARY KEY, nome VARCHAR, unidade VARCHAR, periodicidade VARCHAR);
        CREATE TABLE IF NOT EXISTS fato_indicador (codigo INT, data DATE, valor DOUBLE, PRIMARY KEY (codigo, data));
        CREATE TABLE IF NOT EXISTS log_carga (executado_em TIMESTAMP, codigo INT, linhas_lidas INT, data_maxima DATE);
    """)
    con.executemany("INSERT OR REPLACE INTO dim_serie VALUES (?, ?, ?, ?)", [(c, *s) for c, s in SERIES.items()])
    con.execute((AQUI / "visao_mensal.sql").read_text(encoding="utf-8"))


def carregar(con, codigo: int, linhas: list[tuple]):
    con.execute("BEGIN")
    if linhas:
        con.executemany("INSERT OR REPLACE INTO fato_indicador VALUES (?, ?, ?)", linhas)
    maxima = con.execute("SELECT MAX(data) FROM fato_indicador WHERE codigo = ?", [codigo]).fetchone()[0]
    con.execute("INSERT INTO log_carga VALUES (now()::TIMESTAMP, ?, ?, ?)", [codigo, len(linhas), maxima])
    con.execute("COMMIT")


def executar(con, hoje: date, fonte=extrair):
    criar_esquema(con)
    for codigo, (nome, *_) in SERIES.items():
        ultima = con.execute("SELECT MAX(data) FROM fato_indicador WHERE codigo = ?", [codigo]).fetchone()[0]
        ini = max(INICIO, ultima - REVISAO) if ultima else INICIO
        linhas = transformar(codigo, fonte(codigo, ini, hoje))
        carregar(con, codigo, linhas)
        log.info("%-17s desde %s: %s linhas", nome, ini, len(linhas))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    with duckdb.connect(BANCO) as con:
        executar(con, date.today())
        con.execute(f"COPY visao_mensal TO '{(AQUI / 'visao_mensal.csv').as_posix()}' (HEADER)")
        log.info("total no banco: %s linhas", con.execute("SELECT COUNT(*) FROM fato_indicador").fetchone()[0])
