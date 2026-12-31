import pandas as pd

from executar_local import executar


def linha(pedido, cliente, data, qtd=1, preco=10.0):
    return dict(invoice=pedido, stock_code="A", description="x", quantity=qtd, invoice_date=pd.Timestamp(data),
                price=preco, customer_id=cliente, country="UK")


BRUTO = pd.DataFrame([
    linha("1", 1.0, "2020-01-05"), linha("2", 1.0, "2020-02-10"),   # volta no mês 1
    linha("3", 2.0, "2020-01-20"),                                  # não volta
    linha("C4", 2.0, "2020-02-01", qtd=-1),                         # cancelamento não é retorno
    linha("5", None, "2020-02-01"),                                 # sem cliente
])


def test_cohort_ignora_cancelamento_e_sem_cliente():
    con = executar(BRUTO)
    assert con.execute("SELECT mes_n, clientes, retencao_pct FROM varejo.cohort ORDER BY mes_n").fetchall() == [(0, 2, 100.0), (1, 1, 50.0)]


def test_rfm_uma_linha_por_cliente_e_valor_confere():
    con = executar(BRUTO)
    assert con.execute("SELECT cliente_id, recencia, frequencia, valor FROM varejo.rfm ORDER BY 1").fetchall() == [(1, 1, 2, 20.0), (2, 22, 1, 10.0)]
