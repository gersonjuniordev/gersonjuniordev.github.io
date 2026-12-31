"""Pipeline bronze -> silver -> gold no DuckDB. Só publica os Parquet da gold se todos os testes passarem."""
import re
import sys
import time
from pathlib import Path

import duckdb

AQUI = Path(__file__).parent
ORIGEM = AQUI.parent / "dados_brutos" / "olist"


def bronze(con):
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    for arq in ORIGEM.glob("olist_*.csv"):
        con.execute(f"""CREATE OR REPLACE TABLE bronze.{arq.stem.removeprefix('olist_')} AS
                        SELECT *, now() AS _carregado_em, '{arq.name}' AS _arquivo FROM read_csv('{arq.as_posix()}')""")


def rodar_sql(con, nome):
    con.execute((AQUI / "sql" / nome).read_text(encoding="utf-8"))


def testar(con) -> list[tuple[str, int]]:
    texto = (AQUI / "sql" / "03_testes.sql").read_text(encoding="utf-8")
    return [(nome, len(con.execute(sql).fetchall())) for nome, sql in re.findall(r"-- teste: (.+)\n([^;]+);", texto)]


def publicar(con):
    destino = AQUI / "gold"
    destino.mkdir(exist_ok=True)
    for (tabela,) in con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'gold'").fetchall():
        con.execute(f"COPY gold.{tabela} TO '{(destino / tabela).as_posix()}.parquet' (FORMAT parquet, COMPRESSION snappy)")


if __name__ == "__main__":
    with duckdb.connect(AQUI / "dw.duckdb") as con:
        for nome, etapa in [("bronze", bronze), ("silver", lambda c: rodar_sql(c, "01_silver.sql")), ("gold", lambda c: rodar_sql(c, "02_gold.sql"))]:
            t = time.perf_counter()
            etapa(con)
            print(f"{nome:7s} {time.perf_counter() - t:.1f}s")
        testes = testar(con)
        for nome, falhas in testes:
            print("ok   " if not falhas else "FALHA", nome, f"({falhas})" if falhas else "")
        if any(f for _, f in testes):
            sys.exit("Testes reprovados: a gold não foi publicada.")
        publicar(con)
        print(con.execute("SELECT motivo, COUNT(*) FROM silver.quarentena GROUP BY 1").fetchall())
        print("clientes com mais de uma versão:", con.execute("SELECT COUNT(*) FROM (SELECT cliente_id FROM gold.dim_cliente GROUP BY 1 HAVING COUNT(*) > 1)").fetchone()[0])
        for t in ["fato_vendas", "dim_cliente", "dim_produto", "dim_vendedor", "dim_data"]:
            print(t, con.execute(f"SELECT COUNT(*) FROM gold.{t}").fetchone()[0])
