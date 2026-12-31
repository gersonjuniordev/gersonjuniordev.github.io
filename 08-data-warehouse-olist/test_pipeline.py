"""Prova que os testes de qualidade pegam erro de verdade: corrompe a gold e espera a reprovação."""
import duckdb
import pytest

import pipeline


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect()
    pipeline.bronze(c)
    pipeline.rodar_sql(c, "01_silver.sql")
    pipeline.rodar_sql(c, "02_gold.sql")
    return c


def reprovados(con):
    return {nome for nome, falhas in pipeline.testar(con) if falhas}


def test_base_integra_passa(con):
    assert reprovados(con) == set()


@pytest.mark.parametrize("estrago, teste", [
    ("INSERT INTO gold.fato_vendas SELECT * FROM gold.fato_vendas LIMIT 1", "chave do fato é única"),
    ("DELETE FROM gold.fato_vendas WHERE rowid = 0", "nenhum item se perdeu ou duplicou entre bronze e gold"),
    ("UPDATE gold.fato_vendas SET preco = preco + 0.01 WHERE rowid = 0", "receita da gold bate com a origem, ao centavo"),
    ("UPDATE gold.dim_cliente SET atual = false WHERE cliente_sk = 1", "cada cliente tem exatamente uma versão atual"),
])
def test_erro_e_detectado(con, estrago, teste):
    con.execute("BEGIN")
    con.execute(estrago)
    try:
        assert teste in reprovados(con)
    finally:
        con.execute("ROLLBACK")
