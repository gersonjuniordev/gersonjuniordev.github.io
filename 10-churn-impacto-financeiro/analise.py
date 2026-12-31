"""Churn de telecom: quem abordar para o programa de retenção dar lucro?"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

AQUI = Path(__file__).parent

# Premissas de negócio: NÃO estão na base. Trocar pelos números reais da empresa.
CUSTO_OFERTA = 50.0      # US$ por cliente abordado
SUCESSO = 0.30           # fração dos que sairiam e ficam por causa da oferta
MARGEM = 0.40            # margem sobre a mensalidade
MESES_RETIDOS = 12


def valor_salvo(mensalidade):
    return mensalidade * MARGEM * MESES_RETIDOS


def lucro(abordar, churn, mensalidade, sucesso=SUCESSO):
    """Lucro realizado da campanha: ganha só com quem ia sair e ficou; paga por todos os abordados."""
    return float(np.sum(abordar * (churn * sucesso * valor_salvo(mensalidade) - CUSTO_OFERTA)))


def carregar():
    df = pd.read_csv(AQUI.parent / "dados_brutos" / "telco.csv")
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)  # vazio = cliente com 0 mês
    return df.drop(columns="customerID"), (df["Churn"] == "Yes").astype(int)


def main():
    df, y = carregar()
    X = df.drop(columns="Churn")
    num = ["tenure", "MonthlyCharges", "TotalCharges"]
    cat = [c for c in X if c not in num]
    print(f"clientes {len(X)} | churn {y.mean():.1%}")
    for c in ["Contract", "InternetService", "PaymentMethod"]:
        print(y.groupby(X[c]).agg(["mean", "size"]).round(3).to_string())

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.3, stratify=y, random_state=42)
    prep = make_column_transformer((StandardScaler(), num), (OneHotEncoder(drop="if_binary", handle_unknown="ignore"), cat),
                                   sparse_threshold=0)
    modelos = {
        "base (sem modelo)": DummyClassifier(),
        "regressão logística": make_pipeline(prep, LogisticRegression(max_iter=2000)),
        "gradient boosting": make_pipeline(prep, HistGradientBoostingClassifier(learning_rate=.05, max_iter=150, max_leaf_nodes=8, random_state=42)),
    }
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    for nome, m in modelos.items():
        s = cross_val_score(m, Xtr, ytr, cv=cv, scoring="roc_auc")
        print(f"{nome:20s} AUC {s.mean():.3f} ± {s.std():.3f}")

    # Empate técnico na validação: fica a logística, que é explicável e já sai calibrada
    modelo = modelos["regressão logística"].fit(Xtr, ytr)
    p = modelo.predict_proba(Xte)[:, 1]
    print(f"\nteste: AUC {roc_auc_score(yte, p):.3f} | Brier {brier_score_loss(yte, p):.3f} (base {yte.mean() * (1 - yte.mean()):.3f})")
    faixa = pd.qcut(p, 5, labels=False)
    print("calibração por quintil:\n", pd.DataFrame({"previsto": p, "real": yte.to_numpy()}).groupby(faixa).mean().round(3).to_string())

    mens = Xte["MonthlyCharges"].to_numpy()
    yv = yte.to_numpy()
    esperado = p * SUCESSO * valor_salvo(mens) - CUSTO_OFERTA
    politicas = {
        "Abordar todos": np.ones(len(p), bool),
        "Só risco acima de 50%": p > .5,
        "Lucro esperado positivo": esperado > 0,
    }
    tab = pd.DataFrame({k: {"abordados": int(a.sum()), "churn_alcancado_pct": round(100 * yv[a].sum() / yv.sum(), 1),
                            "lucro_usd": round(lucro(a, yv, mens))} for k, a in politicas.items()}).T
    print("\n", tab.to_string())
    tab.to_csv(AQUI / "politicas.csv")

    print("\nsensibilidade à taxa de sucesso da oferta (US$):")
    sens = []
    for s in [.10, .15, .20, .30, .40]:
        alvo = p * s * valor_salvo(mens) > CUSTO_OFERTA
        sens.append((f"{s:.0%}", int(alvo.sum()), round(lucro(alvo, yv, mens, s)), round(lucro(politicas["Abordar todos"], yv, mens, s))))
    sens = pd.DataFrame(sens, columns=["sucesso", "abordados", "lucro_modelo", "lucro_todos"])
    print(sens.to_string(index=False))
    sens.to_csv(AQUI / "sensibilidade.csv", index=False)

    ordem = np.argsort(-esperado)
    curva = np.cumsum(yv[ordem] * SUCESSO * valor_salvo(mens[ordem]) - CUSTO_OFERTA)
    corte = int((esperado > 0).sum())
    plt.style.use(AQUI.parent / "estilo.mplstyle")
    fig, ax = plt.subplots(figsize=(8.5, 4))
    x = np.arange(1, len(curva) + 1) / len(curva) * 100
    ax.plot(x, curva / 1000)
    ax.axhline(0, color="#191919", lw=1)
    ax.plot(x[corte - 1], curva[corte - 1] / 1000, "o", ms=9, color="#f47230")
    ax.annotate(f"Corte do modelo: abordar {x[corte - 1]:.0f}% da base\nlucro de US$ {curva[corte - 1] / 1000:.1f} mil".replace(".", ","),
                (x[corte - 1], curva[corte - 1] / 1000), xytext=(-60, -90), textcoords="offset points",
                arrowprops={"arrowstyle": "-", "color": "#666666"})
    ax.set(title="Lucro da campanha conforme o tamanho do público (base de teste)", xlabel="% da base abordada, do maior para o menor retorno esperado",
           ylabel="US$ mil")
    (AQUI / "imagens").mkdir(exist_ok=True)
    fig.savefig(AQUI / "imagens" / "lucro.png")


if __name__ == "__main__":
    main()
