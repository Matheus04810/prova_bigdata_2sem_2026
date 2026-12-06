"""Estágio pipeline: executa os estágios anteriores e consolida o resumo."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import dw, ml, nlp, nosql, rdd, sql, stream
from .comum import escrever_json, get_spark, ler_csv, log


def montar_resumo(bruto: Path, tmp: Path, spark) -> dict:
    eventos = stream.executar(str(bruto / "events.jsonl"), str(tmp / "event_counts.csv"), spark)
    nosql.executar(str(bruto / "products.json"), str(tmp / "catalog_query.json"))
    receita_usuario = rdd.executar(str(bruto / "events.jsonl"), str(tmp / "revenue_by_user.csv"), spark)
    sql.executar(str(bruto), str(tmp / "revenue_by_category.csv"), spark)
    dw.executar(str(tmp / "revenue_by_category.csv"), str(tmp / "top_categories.csv"))
    acc = ml.executar(str(bruto / "features.parquet"), str(tmp / "ml_metrics.json"))
    nlp.executar(str(bruto / "reviews.jsonl"), str(tmp / "sentiment.csv"))

    ranque = sorted(ler_csv(tmp / "top_categories.csv"), key=lambda r: int(r["rank"]))
    categorias = [r["category"] for r in ranque]
    contagem = {"neg": 0, "neu": 0, "pos": 0}
    for r in ler_csv(tmp / "sentiment.csv"):
        contagem[r["sentiment"]] += 1
    return {
        "event_counts": {t: int(c) for t, c in eventos},
        "products_por_categoria": json.loads((tmp / "catalog_query.json").read_text(encoding="utf-8")),
        "usuarios_com_receita": len(receita_usuario),
        "categorias_ranqueadas": categorias,
        "top_category": categorias[0] if categorias else None,
        "ml_accuracy": float(acc),
        "sentiment_counts": contagem,
    }


def executar(input_path: str, output_path: str) -> None:
    bruto = Path(input_path)
    spark = get_spark("pipeline")
    with tempfile.TemporaryDirectory(prefix="mf_pipeline_") as d:
        resumo = montar_resumo(bruto, Path(d), spark)
    escrever_json(output_path, resumo)
    log("pipeline: resumo gravado")
