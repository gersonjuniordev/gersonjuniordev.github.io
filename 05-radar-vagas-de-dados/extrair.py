"""Extract: coleta vagas da área de dados na busca pública do portal da Gupy.

Uso leve: uma requisição por segundo, só leitura. Guarda o texto original em dados_brutos/ (fora do Git).
"""
import json
import time
from datetime import date
from pathlib import Path

import requests

API = "https://portal.gupy.io/api/job-search/jobs"
TERMOS = ["analista de dados", "analista de bi", "business intelligence", "power bi", "analytics", "data analyst"]
SAIDA = Path(__file__).parents[1] / "dados_brutos" / "vagas"


def coletar(termo: str) -> list[dict]:
    vagas, offset = [], 0
    while True:
        r = requests.get(API, params={"jobName": termo, "limit": 100, "offset": offset}, timeout=30)
        r.raise_for_status()
        lote = r.json()["data"]
        vagas += lote
        offset += 100
        time.sleep(1)
        # shortcut: até 500 vagas por termo; subir o teto se algum termo passar disso
        if len(lote) < 100 or offset >= 500:
            return vagas


if __name__ == "__main__":
    unicas = {}
    for termo in TERMOS:
        lote = coletar(termo)
        unicas |= {v["id"]: v for v in lote}
        print(f"{termo}: {len(lote)} vagas | únicas até agora: {len(unicas)}")
    SAIDA.mkdir(parents=True, exist_ok=True)
    arq = SAIDA / f"{date.today()}.json"
    arq.write_text(json.dumps(list(unicas.values()), ensure_ascii=False), encoding="utf-8")
    print("gravado", arq.name)
