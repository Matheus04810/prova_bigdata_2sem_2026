"""Estatísticas do dataset em escala, em streaming e sem gravar o dataset.

Reproduz a MESMA sequência do gerar_dados.py (produtos -> eventos -> reviews, mesma
ordem de consumo do RNG) sem guardar a lista de eventos em memória, e calcula:
tamanhos em bytes dos arquivos JSON/JSONL, contagens, receita por categoria, funil,
sentimento x rating e (opcional) a acurácia do estágio ml.

Uso: python scripts/estatisticas_escala.py --seed 42 --volume 5000000 --saida estat.json [--ml]
Validação: com --volume 60 os números batem com data/amostra (ver tests/ ou docs/analise.md).
Não altera gerar_dados.py: apenas o importa.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import types
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "src"))
try:  # no container o pyarrow existe; fora dele só precisamos das funções de geração
    import pyarrow  # noqa: F401
except ImportError:
    for nome in ("pandas", "pyarrow", "pyarrow.parquet"):  # só as funções de geração são usadas
        sys.modules[nome] = types.ModuleType(nome)
    sys.modules["pyarrow"].parquet = sys.modules["pyarrow.parquet"]
import gerar_dados as g  # noqa: E402

for _nome in ("pandas", "pyarrow", "pyarrow.parquet"):  # remove os stubs: o sklearn precisa do pandas real
    if isinstance(sys.modules.get(_nome), types.ModuleType) and not hasattr(sys.modules[_nome], "__file__"):
        del sys.modules[_nome]
from mercadofacil.nlp import classificar  # noqa: E402


def tam_jsonl(reg: dict, cols) -> int:
    return len(json.dumps({c: reg[c] for c in cols}, ensure_ascii=False).encode("utf-8")) + 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--volume", type=int, default=g.VOLUME_ESCALA)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--ml", action="store_true")
    a = ap.parse_args()

    rnd = random.Random(a.seed)
    n_prod, n_rev = g._num_produtos(a.volume), g._num_reviews(a.volume)
    produtos = g._montar_produtos(rnd, n_prod)
    cat = {p["product_id"]: p["category"] for p in produtos}
    preco = {p["product_id"]: p["price"] for p in produtos}
    ids = [p["product_id"] for p in produtos]

    tipos, receita_c, funil = Counter(), defaultdict(int), defaultdict(Counter)
    usuarios_compra, usuarios, prod_vistos = defaultdict(int), set(), set()
    bytes_ev, soma_preco, min_p, max_p = 0, 0.0, 1e18, 0.0
    X, y = [], []
    for i in range(a.volume):  # cópia fiel do laço de g._montar_events, sem acumular a lista
        user_id = g.USER_BASE + rnd.randrange(g.USER_SPAN)
        product_id = ids[rnd.randrange(len(ids))]
        tipo = rnd.choices(g.EVENT_TYPES, weights=g.EVENT_TYPE_WEIGHTS, k=1)[0]
        base = preco[product_id]
        p = round(base * rnd.uniform(0.9, 1.1), 2)
        ev = {"event_id": f"evt-{i:012d}", "user_id": user_id, "product_id": product_id,
              "event_type": tipo, "price": p, "ts": g.TS_BASE + i * g.TS_STEP}
        bytes_ev += tam_jsonl(ev, g.EVENTS_COLS)
        tipos[tipo] += 1
        funil[cat[product_id]][tipo] += 1
        usuarios.add(user_id); prod_vistos.add(product_id)
        soma_preco += p; min_p = min(min_p, p); max_p = max(max_p, p)
        if tipo == "purchase":
            receita_c[cat[product_id]] += round(p * 100)
            usuarios_compra[user_id] += 1
        if a.ml:
            X.append((p, round(p / base, 4), user_id % 10)); y.append(int(tipo == "purchase"))

    reviews = g._montar_reviews(rnd, n_rev, produtos)
    bytes_rv = sum(tam_jsonl(r, g.REVIEWS_COLS) for r in reviews)
    bytes_pr = len(json.dumps([{c: p[c] for c in g.PRODUCTS_COLS} for p in produtos],
                              ensure_ascii=False, indent=2).encode("utf-8")) + 1
    sent, rating_sent, soma_rating = Counter(), defaultdict(list), 0
    for r in reviews:
        s = classificar(r["text"].split())
        sent[s] += 1; rating_sent[s].append(r["rating"]); soma_rating += r["rating"]

    out = {
        "seed": a.seed, "volume": a.volume, "n_produtos": n_prod, "n_reviews": n_rev,
        "bytes": {"events.jsonl": bytes_ev, "products.json": bytes_pr, "reviews.jsonl": bytes_rv},
        "event_counts": dict(sorted(tipos.items())),
        "usuarios_distintos": len(usuarios), "usuarios_com_compra": len(usuarios_compra),
        "produtos_com_evento": len(prod_vistos),
        "preco_evento": {"min": min_p, "max": max_p, "media": round(soma_preco / a.volume, 2)},
        "receita_por_categoria": {c: v / 100 for c, v in sorted(receita_c.items())},
        "funil_por_categoria": {c: dict(sorted(v.items())) for c, v in sorted(funil.items())},
        "sentimento": dict(sorted(sent.items())),
        "rating_medio_por_sentimento": {s: round(sum(v) / len(v), 3) for s, v in sorted(rating_sent.items())},
        "rating_medio": round(soma_rating / n_rev, 3),
    }
    if a.ml:
        import numpy as np
        from sklearn.metrics import accuracy_score
        from sklearn.model_selection import train_test_split
        from sklearn.tree import DecisionTreeClassifier
        Xa, ya = np.array(X), np.array(y)
        Xt, Xe, yt, ye = train_test_split(Xa, ya, test_size=0.3, random_state=42, shuffle=True)
        arvore = DecisionTreeClassifier(random_state=42).fit(Xt, yt)
        out["ml"] = {"accuracy": round(float(accuracy_score(ye, arvore.predict(Xe))), 4),
                     "baseline_maioria": round(float(1 - ye.mean()), 4), "positivos_teste": float(ye.mean()),
                     "profundidade": int(arvore.get_depth()), "folhas": int(arvore.get_n_leaves())}
    a.saida.write_text(json.dumps(out, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1)[:600])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
