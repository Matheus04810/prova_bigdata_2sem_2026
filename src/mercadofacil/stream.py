"""Estágio stream: contagem acumulada por event_type com Spark Structured Streaming.

O arquivo de entrada é dividido em micro-lotes (um arquivo por lote) numa pasta
monitorada. O Spark consome um lote por gatilho (``maxFilesPerTrigger=1``) e
mantém a contagem acumulada em estado (modo ``complete``). O resultado final é o
estado depois de consumir todos os lotes.
"""
from __future__ import annotations

import shutil
import tempfile
import uuid
from pathlib import Path

from .comum import escrever_csv, get_spark, log

LINHAS_POR_LOTE = 10


def _criar_microlotes(entrada: Path, pasta: Path, linhas_por_lote: int) -> int:
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = [l for l in entrada.read_text(encoding="utf-8").splitlines() if l.strip()]
    n = 0
    for i in range(0, len(linhas), linhas_por_lote):
        (pasta / f"lote-{n:06d}.jsonl").write_text(
            "\n".join(linhas[i : i + linhas_por_lote]) + "\n", encoding="utf-8"
        )
        n += 1
    return n


def contar_fluxo(spark, entrada: Path, linhas_por_lote: int = LINHAS_POR_LOTE) -> list[tuple[str, int]]:
    from pyspark.sql.functions import col
    from pyspark.sql.types import DoubleType, LongType, StringType, StructField, StructType

    schema = StructType(
        [
            StructField("event_id", StringType()),
            StructField("user_id", LongType()),
            StructField("product_id", LongType()),
            StructField("event_type", StringType()),
            StructField("price", DoubleType()),
            StructField("ts", LongType()),
        ]
    )
    tmp = Path(tempfile.mkdtemp(prefix="mf_stream_"))
    try:
        fonte = tmp / "fonte"
        n_lotes = _criar_microlotes(entrada, fonte, linhas_por_lote)
        log(f"stream: {n_lotes} micro-lotes criados")
        fluxo = (
            spark.readStream.schema(schema)
            .option("maxFilesPerTrigger", 1)
            .json(str(fonte))
        )
        contagem = fluxo.where(col("event_type").isNotNull()).groupBy("event_type").count()
        nome = "contagem_" + uuid.uuid4().hex
        consulta = (
            contagem.writeStream.outputMode("complete")
            .format("memory")
            .queryName(nome)
            .trigger(availableNow=True)
            .start()
        )
        consulta.awaitTermination()
        linhas = spark.sql(f"SELECT event_type, `count` FROM {nome} ORDER BY event_type").collect()
        return [(r["event_type"], int(r["count"])) for r in linhas]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def executar(input_path: str, output_path: str, spark=None) -> list[tuple[str, int]]:
    spark = spark or get_spark("stream")
    resultado = sorted(contar_fluxo(spark, Path(input_path)))
    escrever_csv(output_path, ["event_type", "count"], resultado)
    log(f"stream: {sum(c for _, c in resultado)} eventos consumidos")
    return resultado
