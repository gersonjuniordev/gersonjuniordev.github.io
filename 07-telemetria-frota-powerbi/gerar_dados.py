"""Gera uma operação FICTÍCIA de frota pesada em 2026. Nenhum dado vem de empresa real.

Padrões plantados de propósito, para o painel ter o que revelar:
fadiga concentrada na madrugada, treinamento em julho que reduz o uso de celular e 6 operadores de risco alto.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
SAIDA = Path(__file__).parent / "dados"
DIAS = pd.date_range("2026-01-01", "2026-12-31")
TURNOS = {"A": 6, "B": 14, "C": 22}

equip = pd.DataFrame({"equipamento_id": range(1, 37)})
equip["tag"] = [f"CM-{i:03d}" for i in equip["equipamento_id"]]
equip["tipo"] = np.select([equip["equipamento_id"] <= 20, equip["equipamento_id"] <= 28], ["Caminhão fora de estrada", "Escavadeira"], "Pá carregadeira")
equip["frente"] = rng.choice(["Frente Norte", "Frente Sul", "Britagem"], 36)
equip["ano_fabricacao"] = rng.integers(2014, 2025, 36)

oper = pd.DataFrame({"operador_id": range(1, 121)})
oper["operador"] = [f"Operador {i:03d}" for i in oper["operador_id"]]
oper["tempo_casa_anos"] = rng.gamma(2, 2.2, 120).round(1)
risco = rng.gamma(4, .25, 120)
risco[rng.choice(120, 6, replace=False)] *= 4

jorn, ev = [], []
for dia in DIAS:
    escalados = rng.permutation(120)
    pos = 0
    for turno, inicio in TURNOS.items():
        for e in equip["equipamento_id"]:
            if rng.random() < .12:  # equipamento parado ou em manutenção
                continue
            op = int(escalados[pos % 120])
            pos += 1
            h = float(np.clip(rng.normal(6.6, .7), 3, 8))
            ocioso = float(np.clip(rng.normal(.16, .06), .02, .5)) * h
            tipo = equip.at[e - 1, "tipo"]
            km = rng.normal(15, 2) * (h - ocioso) if tipo.startswith("Cam") else 0
            litros = {"C": 62, "E": 78, "P": 38}[tipo[0]] * (h - ocioso) * rng.normal(1, .06) + 14 * ocioso
            jorn.append((dia, turno, e, op + 1, round(h, 2), round(ocioso, 2), round(max(km, 0), 1), round(litros, 1)))
            taxas = {"Fadiga": .035 * (2.6 if turno == "C" else 1), "Distração": .045,
                     "Uso de celular": .030 * (.45 if dia >= pd.Timestamp("2026-07-15") else 1)}
            for t, taxa in taxas.items():
                for _ in range(rng.poisson(taxa * risco[op])):
                    hora = rng.uniform(0, 8)
                    if t == "Fadiga" and turno == "C":
                        hora = np.clip(rng.normal(5.6, 1), 0, 7.99)  # pico entre 2h e 5h
                    quando = dia + pd.Timedelta(hours=inicio + hora)
                    ev.append((quando.floor("s"), dia, turno, e, op + 1, t, rng.choice(["Baixa", "Média", "Alta"], p=[.5, .35, .15]),
                               rng.choice(["Confirmado", "Falso positivo"], p=[.82, .18]), round(float(rng.lognormal(1.7, .6)), 1)))

jorn = pd.DataFrame(jorn, columns=["data", "turno", "equipamento_id", "operador_id", "horas_operadas", "horas_ociosas", "km", "litros"])
ev = pd.DataFrame(ev, columns=["data_hora", "data", "turno", "equipamento_id", "operador_id", "tipo_evento", "severidade", "validacao", "minutos_resposta"])
jorn.insert(0, "jornada_id", range(1, len(jorn) + 1))
ev.insert(0, "evento_id", range(1, len(ev) + 1))

if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    for nome, df in {"equipamentos": equip, "operadores": oper, "jornadas": jorn, "eventos": ev}.items():
        df.to_csv(SAIDA / f"{nome}.csv", index=False, encoding="utf-8")
        print(nome, len(df))
    ok = ev[ev["validacao"] == "Confirmado"]
    print(f"eventos confirmados por 1.000 h: {1000 * len(ok) / jorn['horas_operadas'].sum():.2f}")
    print(ok.pivot_table(index="tipo_evento", columns="turno", values="evento_id", aggfunc="count"))
    assert ev["equipamento_id"].isin(equip["equipamento_id"]).all() and ev["operador_id"].isin(oper["operador_id"]).all()
