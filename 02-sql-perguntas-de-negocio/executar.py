"""Roda consultas.sql no DuckDB e grava as respostas em resultados.md."""
from pathlib import Path

import duckdb

AQUI = Path(__file__).parent
DADOS = AQUI.parent / "dados_brutos" / "olist"

con = duckdb.connect()
for arq in DADOS.glob("olist_*.csv"):
    con.execute(f"CREATE TABLE {arq.stem.removeprefix('olist_')} AS SELECT * FROM read_csv('{arq.as_posix()}')")

saida = ["# Resultados\n\nGerado por `executar.py`. Base: Olist, set/2016 a out/2018.\n"]
for bloco in (AQUI / "consultas.sql").read_text(encoding="utf-8").split("-- Q")[1:]:
    titulo, sql = bloco.split("\n", 1)
    res = con.execute(sql)
    colunas = [d[0] for d in res.description]
    linhas = res.fetchall()
    assert linhas, f"Q{titulo} não retornou linhas"
    saida.append(f"## Q{titulo}\n\n| {' | '.join(colunas)} |\n|{'---|' * len(colunas)}")
    saida += [f"| {' | '.join(str(v) for v in linha)} |" for linha in linhas]
    saida.append("")
(AQUI / "resultados.md").write_text("\n".join(saida), encoding="utf-8")
print("resultados.md atualizado")
