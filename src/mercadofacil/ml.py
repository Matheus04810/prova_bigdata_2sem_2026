"""Estágio ml: árvore de decisão para prever ``converteu``."""
from __future__ import annotations

from .comum import escrever_json, log

FEATURES = ["price", "price_ratio", "user_bucket"]
ROTULO = "converteu"


def treinar_avaliar(df) -> float:
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    X = df[FEATURES]
    y = df[ROTULO]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42, shuffle=True)
    modelo = DecisionTreeClassifier(random_state=42).fit(X_tr, y_tr)
    return round(float(accuracy_score(y_te, modelo.predict(X_te))), 4)


def executar(input_path: str, output_path: str) -> float:
    import pandas as pd

    acc = treinar_avaliar(pd.read_parquet(input_path))
    escrever_json(output_path, {"accuracy": acc})
    log(f"ml: accuracy={acc}")
    return acc
