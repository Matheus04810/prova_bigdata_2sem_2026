"""Implementações de referência em Python puro, independentes dos estágios."""
import json
from collections import Counter, defaultdict

from conftest import AMOSTRA


def eventos():
    return [json.loads(l) for l in (AMOSTRA / "events.jsonl").read_text().splitlines() if l.strip()]


def produtos():
    return json.loads((AMOSTRA / "products.json").read_text())


def receita_por_categoria():
    cat = {p["product_id"]: p["category"] for p in produtos()}
    centavos = defaultdict(int)
    for e in eventos():
        if e["event_type"] == "purchase":
            centavos[cat[e["product_id"]]] += round(e["price"] * 100)
    return {c: v / 100 for c, v in sorted(centavos.items())}


def receita_por_usuario():
    centavos = defaultdict(int)
    for e in eventos():
        if e["event_type"] == "purchase":
            centavos[e["user_id"]] += round(e["price"] * 100)
    return {u: v / 100 for u, v in sorted(centavos.items())}


def contagem_eventos():
    return dict(sorted(Counter(e["event_type"] for e in eventos()).items()))
