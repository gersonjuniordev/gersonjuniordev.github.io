"""Baixa todas as bases públicas usadas nos projetos para dados_brutos/. Pula o que já existe."""
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

DESTINO = Path(__file__).parent / "dados_brutos"
OLIST = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
ANP = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis"

ARQUIVOS = {
    f"olist/olist_{t}.csv": f"{OLIST}olist_{t}_dataset.csv"
    for t in ["customers", "order_items", "order_payments", "order_reviews", "orders", "products", "sellers"]
} | {
    "olist/traducao_categorias.csv": OLIST + "product_category_name_translation.csv",
    "telco.csv": "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv",
    "hillstrom.csv": "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv",
    "online_retail.zip": "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip",
}


def links_anp(anos=("2025", "2026")) -> dict[str, str]:
    """A ANP muda o padrão do nome do arquivo todo mês; por isso os links saem da própria página."""
    html = requests.get(ANP, timeout=60).text
    achados = {}
    for url in re.findall(r'https?://[^"]+\.csv', html):
        m = re.search(r"/dsan/(\d{4})/", url)
        nome = url.rsplit("/", 1)[1]
        if m and m[1] in anos and "gasolina" in nome:
            mes = re.match(r"(\d{2})-", nome) or re.search(r"-(\d{2})\.csv", nome)
            achados[f"anp/{m[1]}-{mes[1]}.csv"] = url
    return achados


def baixar(item):
    destino, url = DESTINO / item[0], item[1]
    if destino.exists():
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=180)
    r.raise_for_status()
    parcial = destino.with_suffix(".parcial")
    parcial.write_bytes(r.content)
    parcial.rename(destino)
    print("ok", item[0], f"{len(r.content) / 1e6:.1f} MB")


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(baixar, (ARQUIVOS | links_anp()).items()))
    with zipfile.ZipFile(DESTINO / "online_retail.zip") as z:
        z.extract("online_retail_II.xlsx", DESTINO)
    print("Bases prontas em", DESTINO)
