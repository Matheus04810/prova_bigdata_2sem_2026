"""Confere silver, gold e quarentena do job contra uma referência em Python puro.

Uso: python conferir_local.py --raw <dir limpo> --saida <dir do job> [--esperado esperado.json]
Sai com código != 0 se algo divergir. Requer pandas e pyarrow (já no container).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, type=Path, help="raw LIMPO (sem defeitos)")
    ap.add_argument("--saida", required=True, type=Path, help="pasta com silver/, gold/ e quarentena/")
    ap.add_argument("--esperado", type=Path, help="esperado.json gerado por sujar_dados.py")
    a = ap.parse_args()
    erros: list[str] = []

    eventos = [json.loads(l) for l in (a.raw / "events.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    produtos = json.loads((a.raw / "products.json").read_text(encoding="utf-8"))
    reviews = [l for l in (a.raw / "reviews.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    cat = {p["product_id"]: p["category"] for p in produtos}

    rec: dict[str, int] = defaultdict(int)
    funil: dict[str, Counter] = defaultdict(Counter)
    for e in eventos:
        c = cat[e["product_id"]]
        funil[c][e["event_type"]] += 1
        if e["event_type"] == "purchase":
            rec[c] += round(e["price"] * 100)

    def conferir(nome, obtido, esp):
        if obtido != esp:
            erros.append(f"{nome}: obtido={obtido} esperado={esp}")

    conferir("silver/events", len(pd.read_parquet(a.saida / "silver/events")), len(eventos))
    conferir("silver/products", len(pd.read_parquet(a.saida / "silver/products")), len(produtos))
    conferir("silver/reviews", len(pd.read_parquet(a.saida / "silver/reviews")), len(reviews))

    g = pd.read_parquet(a.saida / "gold/receita_por_categoria").sort_values("category")
    conferir("gold/receita categorias", list(g["category"]), sorted(rec))
    for _, r in g.iterrows():
        if abs(r["revenue"] - rec[r["category"]] / 100) > 0.011:
            erros.append(f"gold/receita {r['category']}: {r['revenue']} != {rec[r['category']] / 100:.2f}")

    f = pd.read_parquet(a.saida / "gold/funil_por_categoria").set_index("category")
    for c, cnt in funil.items():
        if (int(f.loc[c, "views"]), int(f.loc[c, "add_to_cart"]), int(f.loc[c, "purchases"])) != (
            cnt["view"], cnt["add_to_cart"], cnt["purchase"]):
            erros.append(f"gold/funil {c} divergente")

    fato = a.saida / "gold/fato_eventos_plano"
    if fato.exists():
        conferir("gold/fato plano", len(pd.read_parquet(fato)), len(eventos))
        conferir("gold/fato particionado", len(pd.read_parquet(a.saida / "gold/fato_eventos_particionado")), len(eventos))

    try:
        q = pd.read_parquet(a.saida / "quarentena")
    except Exception:  # pasta sem arquivos: nada foi rejeitado
        q = pd.DataFrame({"origem": [], "motivo": []})
    if "origem" not in q.columns:  # arquivo vazio, sem a coluna de partição
        q = pd.DataFrame({"origem": [], "motivo": []})
    obtido = {f"{o}:{m}": int(n) for (o, m), n in q.groupby(["origem", "motivo"], observed=True).size().items()}
    if a.esperado:
        conferir("quarentena", dict(sorted(obtido.items())), json.loads(a.esperado.read_text()))
    elif obtido:
        erros.append(f"quarentena deveria estar vazia com raw limpo: {obtido}")

    if erros:
        print("FALHOU:\n  " + "\n  ".join(erros), file=sys.stderr)
        return 1
    print("OK: silver, gold e quarentena conferem com a referência.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
