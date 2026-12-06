"""Estágio rdd: receita por usuário com a API de baixo nível (RDD)."""
from __future__ import annotations

import json

from .comum import centavos_para_texto, escrever_csv, get_spark, log


def _para_par(linha: str):
    e = json.loads(linha)
    # Soma em centavos inteiros: exata, independente da ordem de agregação.
    return int(e["user_id"]), int(round(float(e["price"]) * 100))


def _eh_compra(linha: str) -> bool:
    return json.loads(linha).get("event_type") == "purchase"


def receita_por_usuario(spark, entrada: str) -> list[tuple[int, int]]:
    sc = spark.sparkContext
    return (
        sc.textFile(entrada)
        .filter(lambda l: l.strip() != "")          # transformação
        .filter(_eh_compra)                          # transformação
        .map(_para_par)                              # transformação -> (user_id, centavos)
        .reduceByKey(lambda a, b: a + b)             # transformação com shuffle
        .sortByKey(ascending=True)                   # user_id numérico crescente
        .collect()                                   # ação
    )


def executar(input_path: str, output_path: str, spark=None) -> list[tuple[int, int]]:
    spark = spark or get_spark("rdd")
    resultado = receita_por_usuario(spark, input_path)
    escrever_csv(
        output_path,
        ["user_id", "revenue"],
        [(u, centavos_para_texto(c)) for u, c in resultado],
    )
    log(f"rdd: {len(resultado)} usuários com compra")
    return resultado
