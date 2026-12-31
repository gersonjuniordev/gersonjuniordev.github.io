from datetime import date

import duckdb
import pytest

import etl


def fonte_falsa(codigo, ini, fim):
    if codigo not in (432, 433):
        return []
    return [{"data": f"01/{m:02d}/2024", "valor": "1.00" if codigo == 433 else "10"}
            for m in range(1, 13) if ini <= date(2024, m, 1) <= fim]


def test_transformar_descarta_vazio_e_duplicado():
    linhas = [{"data": "02/01/2024", "valor": "5"}, {"data": "01/01/2024", "valor": ""}, {"data": "02/01/2024", "valor": "6"}]
    assert etl.transformar(1, linhas) == [(1, date(2024, 1, 2), 6.0)]


def test_carga_e_idempotente():
    con = duckdb.connect()
    etl.executar(con, date(2024, 12, 31), fonte_falsa)
    antes = con.execute("SELECT * FROM fato_indicador ORDER BY ALL").fetchall()
    etl.executar(con, date(2024, 12, 31), fonte_falsa)
    assert con.execute("SELECT * FROM fato_indicador ORDER BY ALL").fetchall() == antes
    assert len(antes) == 24


def test_ipca_composto_e_juro_real():
    con = duckdb.connect()
    etl.executar(con, date(2024, 12, 31), fonte_falsa)
    linhas = con.execute("SELECT ipca_12m, juro_real_12m FROM visao_mensal ORDER BY mes").fetchall()
    assert linhas[10][0] is None  # 11 meses não fecham a janela
    assert linhas[11][0] == pytest.approx(100 * (1.01 ** 12 - 1))
    assert linhas[11][1] == pytest.approx(100 * (1.10 / 1.01 ** 12 - 1))


def test_janela_maior_que_dez_anos_e_fatiada(monkeypatch):
    janelas = []

    class Resposta:
        status_code, ok = 200, True
        json = staticmethod(lambda: [])

    monkeypatch.setattr(etl.requests, "get", lambda url, timeout, params: janelas.append(params) or Resposta())
    etl.extrair(1, date(2015, 1, 1), date(2026, 6, 30))
    assert [(j["dataInicial"], j["dataFinal"]) for j in janelas] == [
        ("01/01/2015", "31/12/2024"), ("01/01/2025", "30/06/2026")]
