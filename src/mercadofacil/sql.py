"""Estágio sql: receita por categoria com Spark SQL sobre Parquet."""
from __future__ import annotations

from pathlib import Path

from .comum import escrever_csv, get_spark, log

CONSULTA = """
SELECT p.category AS category,
       ROUND(SUM(e.price), 2) AS revenue
FROM events e
JOIN products p ON e.product_id = p.product_id
WHERE e.event_type = 'purchase'
GROUP BY p.category
ORDER BY p.category
"""


def receita_por_categoria(spark, diretorio: str) -> list[tuple[str, float]]:
    base = Path(diretorio)
    spark.read.parquet(str(base / "events.parquet")).createOrReplaceTempView("events")
    spark.read.parquet(str(base / "products.parquet")).createOrReplaceTempView("products")
    return [(r["category"], float(r["revenue"])) for r in spark.sql(CONSULTA).collect()]


def executar(input_path: str, output_path: str, spark=None) -> list[tuple[str, float]]:
    spark = spark or get_spark("sql")
    resultado = receita_por_categoria(spark, input_path)
    escrever_csv(output_path, ["category", "revenue"], [(c, f"{r:.2f}") for c, r in resultado])
    log(f"sql: {len(resultado)} categorias")
    return resultado
