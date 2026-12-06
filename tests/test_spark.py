"""Estágios Spark: rodam no container (pyspark e pyarrow instalados)."""
import csv
import json

import pytest

pytest.importorskip("pyspark")
pytest.importorskip("pyarrow")

from conftest import AMOSTRA, RAIZ
import referencia as ref
from mercadofacil import pipeline, rdd, sql, stream
from mercadofacil.comum import get_spark


@pytest.fixture(scope="module")
def spark():
    s = get_spark("testes")
    yield s
    s.stop()


def _csv(c):
    with open(c, encoding="utf-8", newline="") as fh:
        return list(csv.reader(fh))


def test_stream(spark, tmp_path):
    saida = tmp_path / "ec.csv"
    stream.executar(str(AMOSTRA / "events.jsonl"), str(saida), spark)
    linhas = _csv(saida)
    assert linhas[0] == ["event_type", "count"]
    assert {t: int(c) for t, c in linhas[1:]} == ref.contagem_eventos()
    assert [l[0] for l in linhas[1:]] == sorted(l[0] for l in linhas[1:])


def test_rdd(spark, tmp_path):
    saida = tmp_path / "r.csv"
    rdd.executar(str(AMOSTRA / "events.jsonl"), str(saida), spark)
    linhas = _csv(saida)
    assert linhas[0] == ["user_id", "revenue"]
    assert {int(u): r for u, r in linhas[1:]} == {u: f"{v:.2f}" for u, v in ref.receita_por_usuario().items()}
    ids = [int(l[0]) for l in linhas[1:]]
    assert ids == sorted(ids)


def test_sql(spark, tmp_path):
    saida = tmp_path / "s.csv"
    sql.executar(str(AMOSTRA), str(saida), spark)
    linhas = _csv(saida)
    assert linhas[0] == ["category", "revenue"]
    assert dict(linhas[1:]) == {c: f"{v:.2f}" for c, v in ref.receita_por_categoria().items()}


def test_pipeline(tmp_path):
    saida = tmp_path / "p.json"
    pipeline.executar(str(AMOSTRA), str(saida))
    r = json.loads(saida.read_text())
    assert r["event_counts"] == ref.contagem_eventos()
    assert r["products_por_categoria"] == {"eletronicos": 4, "livros": 3, "moda": 3}
    assert r["usuarios_com_receita"] == len(ref.receita_por_usuario())
    assert r["categorias_ranqueadas"] == ["livros", "eletronicos", "moda"]
    assert r["top_category"] == "livros"
    assert set(r["sentiment_counts"]) == {"neg", "neu", "pos"}
    assert isinstance(r["ml_accuracy"], float)
