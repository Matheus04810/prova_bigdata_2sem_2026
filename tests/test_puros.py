import csv
import json
import random
import string
import subprocess
import sys

import pytest

from conftest import AMOSTRA, RAIZ
import referencia as ref
from mercadofacil import dw, nlp, nosql, viz, wordcount


def _csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as fh:
        return list(csv.reader(fh))


def run(*args):
    return subprocess.run([str(RAIZ / "run.sh"), *args], capture_output=True, text=True)


# ------------------------------------------------------------------ wordcount
def test_wordcount_ordenacao_e_contagem(tmp_path):
    saida = tmp_path / "wc.csv"
    assert run("wordcount", "--input", str(AMOSTRA / "titles.txt"), "--output", str(saida)).returncode == 0
    linhas = _csv(saida)
    assert linhas[0] == ["word", "count"]
    dados = [(w, int(c)) for w, c in linhas[1:]]
    assert dados == sorted(dados, key=lambda x: (-x[1], x[0]))
    esperado = {}
    for l in (AMOSTRA / "titles.txt").read_text().splitlines():
        for w in l.split():
            esperado[w] = esperado.get(w, 0) + 1
    assert dict(dados) == esperado


def test_wordcount_muitos_splits_e_maiusculas():
    linhas = ["A a b"] * 2500 + ["b"]
    assert dict(wordcount.contar(linhas)) == {"A": 2500, "a": 2500, "b": 2501}


# ------------------------------------------------------------------ nosql
def test_nosql_contagem(tmp_path):
    saida = tmp_path / "q.json"
    assert run("nosql", "--input", str(AMOSTRA / "products.json"), "--output", str(saida)).returncode == 0
    obj = json.loads(saida.read_text())
    assert obj == {"eletronicos": 4, "livros": 3, "moda": 3}
    assert list(obj) == sorted(obj)


def _produto_aleatorio(rnd, i):
    return {
        "product_id": str(i) if rnd.random() < 0.5 else i,
        "category": rnd.choice(["casa", "moda", "livros"]),
        "brand": "".join(rnd.choices(string.ascii_lowercase, k=5)),
        "price": rnd.choice([10, 10.5, "99.9", 3]),
        "title": "".join(rnd.choices(string.ascii_lowercase + " áç", k=12)),
    }


def test_nosql_round_trip():
    rnd = random.Random(7)
    for _ in range(200):
        x = json.dumps([_produto_aleatorio(rnd, i) for i in range(rnd.randrange(0, 8))])
        p1 = nosql.parse(x)
        assert nosql.parse(nosql.imprimir(p1)) == p1


def test_nosql_round_trip_amostra_e_ordem_dos_campos():
    p = nosql.parse((AMOSTRA / "products.json").read_text())
    assert all(list(d) == list(nosql.CAMPOS) for d in p)
    assert all(isinstance(d["product_id"], int) and isinstance(d["price"], float) for d in p)
    assert nosql.parse(nosql.imprimir(p)) == p


# ------------------------------------------------------------------ nlp
def test_nlp_regras():
    assert nlp.classificar("produto ok".split()) == "neu"
    assert nlp.classificar([]) == "neu"
    assert nlp.classificar("nao recomendo".split()) == "neu"  # 1 neg x 1 pos
    assert nlp.classificar("pessimo quebrou rapido".split()) == "neg"  # 2 x 1
    assert nlp.classificar("excelente adorei".split()) == "pos"


def test_nlp_estagio(tmp_path):
    saida = tmp_path / "s.csv"
    assert run("nlp", "--input", str(AMOSTRA / "reviews.jsonl"), "--output", str(saida)).returncode == 0
    linhas = _csv(saida)
    assert linhas[0] == ["review_id", "tokens", "sentiment"]
    assert [l[0] for l in linhas[1:]] == sorted(l[0] for l in linhas[1:])
    assert linhas[1] == ["rev-000000000000", "6", "neg"]


# ------------------------------------------------------------------ dw / viz
def test_dw_top5_e_desempate():
    entrada = [{"category": c, "revenue": r} for c, r in
               [("b", "10.00"), ("a", "10.00"), ("c", "5.00"), ("d", "4.00"), ("e", "3.00"), ("f", "1.00")]]
    assert dw.top_categorias(entrada) == [
        ("a", "10.00", 1), ("b", "10.00", 2), ("c", "5.00", 3), ("d", "4.00", 4), ("e", "3.00", 5)]


def test_dw_viz_encadeados(tmp_path):
    rbc = tmp_path / "rbc.csv"
    rbc.write_text("category,revenue\n" + "".join(f"{c},{r:.2f}\n" for c, r in ref.receita_por_categoria().items()))
    top, dash = tmp_path / "top.csv", tmp_path / "dash.csv"
    assert run("dw", "--input", str(rbc), "--output", str(top)).returncode == 0
    assert run("viz", "--input", str(top), "--output", str(dash)).returncode == 0
    linhas = _csv(dash)
    assert linhas[0] == ["category", "revenue", "rank", "pct_share"]
    assert [l[0] for l in linhas[1:]] == ["livros", "eletronicos", "moda"]
    assert [l[3] for l in linhas[1:]] == ["48.76", "37.42", "13.83"]


# ------------------------------------------------------------------ cli
def test_cli_erros(tmp_path):
    assert run("inexistente", "--input", str(AMOSTRA), "--output", str(tmp_path / "x")).returncode != 0
    assert run("dw", "--input", str(tmp_path / "nao-existe"), "--output", str(tmp_path / "x")).returncode != 0
    assert run().returncode != 0


# ------------------------------------------------------------------ ml
def test_ml_acuracia_amostra():
    pd = pytest.importorskip("pandas")
    pytest.importorskip("sklearn")
    from mercadofacil import ml

    pr = {p["product_id"]: p for p in ref.produtos()}
    linhas = [
        dict(price=e["price"], price_ratio=round(e["price"] / pr[e["product_id"]]["price"], 4),
             user_bucket=e["user_id"] % 10, converteu=int(e["event_type"] == "purchase"))
        for e in ref.eventos()
    ]
    acc = ml.treinar_avaliar(pd.DataFrame(linhas))
    assert 0.0 <= acc <= 1.0 and acc == round(acc, 4)
