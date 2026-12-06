"""Copia um raw limpo e injeta defeitos conhecidos, para testar silver e quarentena.

Uso: python sujar_dados.py --raw <dir limpo> --saida <dir sujo>
Gera <saida>/events.jsonl, products.json, reviews.jsonl e esperado.json
(contagem esperada da quarentena por "origem:motivo").
Não altera os arquivos de entrada nem gerar_dados.py.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, type=Path)
    ap.add_argument("--saida", required=True, type=Path)
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)

    eventos = [json.loads(l) for l in (a.raw / "events.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    produtos = json.loads((a.raw / "products.json").read_text(encoding="utf-8"))
    reviews = [json.loads(l) for l in (a.raw / "reviews.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    pid = produtos[0]["product_id"]
    base = eventos[0]
    esperado: Counter = Counter()

    linhas_ev = [json.dumps(e) for e in eventos]
    ruins = [
        ({**base, "event_id": "evt-ruim-tipo", "event_type": "refund"}, "events:event_type_fora_do_dominio"),
        ({**base, "event_id": "evt-ruim-preco", "price": -5.0}, "events:price_invalido"),
        ({**base, "event_id": "evt-ruim-preco-zero", "price": 0}, "events:price_invalido"),
        ({**base, "event_id": "evt-ruim-preco-texto", "price": "abc"}, "events:price_tipo_invalido"),
        ({**base, "event_id": None}, "events:event_id_nulo"),
        ({**base, "event_id": "evt-ruim-user", "user_id": "x"}, "events:user_id_tipo_invalido"),
        ({**base, "event_id": "evt-ruim-orfao", "product_id": 99999999}, "events:produto_inexistente"),
        ({**eventos[1], "price": eventos[1]["price"] + 1, "ts": eventos[1]["ts"] + 100000}, "events:duplicata_event_id"),
    ]
    for reg, motivo in ruins:
        linhas_ev.append(json.dumps(reg))
        esperado[motivo] += 1
    linhas_ev.append('{"event_id": "evt-truncado", "user_id": ')
    esperado["events:registro_corrompido"] += 1
    (a.saida / "events.jsonl").write_text("\n".join(linhas_ev) + "\n", encoding="utf-8")

    prod_sujos = list(produtos)
    prod_sujos.append({**produtos[1], "price": produtos[1]["price"] + 1})  # mesma PK
    esperado["products:duplicata_product_id"] += 1
    prod_sujos.append({"product_id": 88888888, "category": "casa", "brand": "acme", "price": 0, "title": "ruim"})
    esperado["products:price_invalido"] += 1
    (a.saida / "products.json").write_text(json.dumps(prod_sujos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    linhas_rv = [json.dumps(r) for r in reviews]
    for reg, motivo in [
        ({**reviews[0], "review_id": "rev-ruim-nota", "rating": 9}, "reviews:rating_fora_da_faixa"),
        ({**reviews[1], "text": "outro texto"}, "reviews:duplicata_review_id"),
        ({**reviews[0], "review_id": "rev-ruim-orfa", "product_id": 99999999}, "reviews:produto_inexistente"),
    ]:
        linhas_rv.append(json.dumps(reg))
        esperado[motivo] += 1
    (a.saida / "reviews.jsonl").write_text("\n".join(linhas_rv) + "\n", encoding="utf-8")

    (a.saida / "esperado.json").write_text(json.dumps(dict(sorted(esperado.items())), indent=2) + "\n", encoding="utf-8")
    print(f"[sujar] defeitos injetados: {sum(esperado.values())} em {a.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
