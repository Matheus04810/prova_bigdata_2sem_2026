"""ETL da MercadoFacil: raw -> silver (validada) -> gold (tabelas de negócio).

Roda no AWS Glue 4.0 (Spark 3.3) e localmente (Spark 3.5, no container).

  Glue:   --bucket <bucket>            (raw/, silver/, gold/, quarentena/ no S3)
  Local:  --raw <dir> --silver <dir> --gold <dir> --quarentena <dir>

Regras de validação documentadas em aws-lab/REGRAS_SILVER.md.
"""
from __future__ import annotations

import argparse
import sys

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType

TIPOS_EVENTO = ["view", "add_to_cart", "purchase"]
COLS_EVENTS = ["event_id", "user_id", "product_id", "event_type", "price", "ts"]
COLS_PRODUCTS = ["product_id", "category", "brand", "price", "title"]
COLS_REVIEWS = ["review_id", "product_id", "rating", "text"]


def _schema_texto(colunas: list[str]) -> StructType:
    """Tudo como texto + coluna de registro corrompido: a tipagem é feita (e validada) depois."""
    return StructType([StructField(c, StringType()) for c in colunas] + [StructField("_corrupt", StringType())])


# ----------------------------------------------------------------------------- leitura
def ler_eventos(spark: SparkSession, raw: str) -> DataFrame:
    return (
        spark.read.schema(_schema_texto(COLS_EVENTS))
        .option("mode", "PERMISSIVE")
        .option("columnNameOfCorruptRecord", "_corrupt")
        .json(f"{raw}/events.jsonl")
    )


def ler_produtos(spark: SparkSession, raw: str) -> DataFrame:
    return (
        spark.read.schema(_schema_texto(COLS_PRODUCTS))
        .option("multiLine", "true")
        .option("mode", "PERMISSIVE")
        .option("columnNameOfCorruptRecord", "_corrupt")
        .json(f"{raw}/products.json")
    )


def ler_reviews(spark: SparkSession, raw: str) -> DataFrame:
    return (
        spark.read.schema(_schema_texto(COLS_REVIEWS))
        .option("mode", "PERMISSIVE")
        .option("columnNameOfCorruptRecord", "_corrupt")
        .json(f"{raw}/reviews.jsonl")
    )


# ----------------------------------------------------------------------------- validação
def _vazio(c: str):
    return F.col(c).isNull() | (F.trim(F.col(c)) == "")


def _primeiro_motivo(*regras):
    """Primeiro motivo de rejeição que se aplica (null = registro válido)."""
    return F.coalesce(*[F.when(cond, F.lit(motivo)) for cond, motivo in regras])


def _separar(df: DataFrame, motivo: F.Column, colunas_brutas: list[str], origem: str):
    marcado = df.withColumn("_motivo", motivo)
    validos = marcado.where(F.col("_motivo").isNull()).drop("_motivo")
    rejeitados = marcado.where(F.col("_motivo").isNotNull()).select(
        F.lit(origem).alias("origem"),
        F.col("_motivo").alias("motivo"),
        F.coalesce(F.col("_corrupt"), F.to_json(F.struct(*[F.col(c) for c in colunas_brutas]))).alias("registro"),
    )
    return validos, rejeitados


def _deduplicar(validos: DataFrame, chave: str, ordem: list[str], origem: str, colunas_brutas: list[str]):
    janela = Window.partitionBy(chave).orderBy(*[F.col(c).asc() for c in ordem])
    numerado = validos.withColumn("_n", F.row_number().over(janela))
    unicos = numerado.where(F.col("_n") == 1).drop("_n")
    duplicados = numerado.where(F.col("_n") > 1).select(
        F.lit(origem).alias("origem"),
        F.lit(f"duplicata_{chave}").alias("motivo"),
        F.to_json(F.struct(*[F.col(c) for c in colunas_brutas])).alias("registro"),
    )
    return unicos, duplicados


def silver_produtos(df: DataFrame):
    t = (
        df.withColumn("_pid", F.col("product_id").cast("long"))
        .withColumn("_preco", F.col("price").cast("double"))
    )
    motivo = _primeiro_motivo(
        (F.col("_corrupt").isNotNull(), "registro_corrompido"),
        (_vazio("product_id"), "product_id_nulo"),
        (F.col("_pid").isNull(), "product_id_tipo_invalido"),
        (_vazio("category"), "category_nula"),
        (_vazio("brand"), "brand_nula"),
        (_vazio("title"), "title_nulo"),
        (_vazio("price"), "price_nulo"),
        (F.col("_preco").isNull() | F.isnan("_preco"), "price_tipo_invalido"),
        (F.col("_preco") <= 0, "price_invalido"),
    )
    validos, rejeitados = _separar(t, motivo, COLS_PRODUCTS, "products")
    unicos, duplicados = _deduplicar(validos, "product_id", ["_pid", "title"], "products", COLS_PRODUCTS)
    silver = unicos.select(
        F.col("_pid").alias("product_id"),
        F.trim("category").alias("category"),
        F.trim("brand").alias("brand"),
        F.round("_preco", 2).alias("price"),
        F.trim("title").alias("title"),
    )
    return silver, rejeitados.unionByName(duplicados)


def silver_eventos(df: DataFrame, produtos_silver: DataFrame):
    t = (
        df.withColumn("_uid", F.col("user_id").cast("long"))
        .withColumn("_pid", F.col("product_id").cast("long"))
        .withColumn("_ts", F.col("ts").cast("long"))
        .withColumn("_preco", F.col("price").cast("double"))
    )
    motivo = _primeiro_motivo(
        (F.col("_corrupt").isNotNull(), "registro_corrompido"),
        (_vazio("event_id"), "event_id_nulo"),
        (_vazio("user_id"), "user_id_nulo"),
        (F.col("_uid").isNull(), "user_id_tipo_invalido"),
        (_vazio("product_id"), "product_id_nulo"),
        (F.col("_pid").isNull(), "product_id_tipo_invalido"),
        (_vazio("ts"), "ts_nulo"),
        (F.col("_ts").isNull(), "ts_tipo_invalido"),
        (F.col("event_type").isNull() | ~F.col("event_type").isin(TIPOS_EVENTO), "event_type_fora_do_dominio"),
        (_vazio("price"), "price_nulo"),
        (F.col("_preco").isNull() | F.isnan("_preco"), "price_tipo_invalido"),
        (F.col("_preco") <= 0, "price_invalido"),
    )
    validos, rejeitados = _separar(t, motivo, COLS_EVENTS, "events")
    unicos, duplicados = _deduplicar(
        validos, "event_id", ["_ts", "_uid", "_pid", "event_type", "_preco"], "events", COLS_EVENTS
    )
    ids = F.broadcast(produtos_silver.select(F.col("product_id").alias("_ok")))
    com_produto = unicos.join(ids, unicos["_pid"] == F.col("_ok"), "left")
    orfaos = com_produto.where(F.col("_ok").isNull()).select(
        F.lit("events").alias("origem"),
        F.lit("produto_inexistente").alias("motivo"),
        F.to_json(F.struct(*[F.col(c) for c in COLS_EVENTS])).alias("registro"),
    )
    silver = com_produto.where(F.col("_ok").isNotNull()).select(
        F.col("event_id"),
        F.col("_uid").alias("user_id"),
        F.col("_pid").alias("product_id"),
        F.col("event_type"),
        F.round("_preco", 2).alias("price"),
        F.col("_ts").alias("ts"),
        F.col("_ts").cast("timestamp").alias("event_ts"),
    )
    return silver, rejeitados.unionByName(duplicados).unionByName(orfaos)


def silver_reviews(df: DataFrame, produtos_silver: DataFrame):
    t = (
        df.withColumn("_pid", F.col("product_id").cast("long"))
        .withColumn("_rating", F.col("rating").cast("int"))
    )
    motivo = _primeiro_motivo(
        (F.col("_corrupt").isNotNull(), "registro_corrompido"),
        (_vazio("review_id"), "review_id_nulo"),
        (_vazio("product_id"), "product_id_nulo"),
        (F.col("_pid").isNull(), "product_id_tipo_invalido"),
        (_vazio("rating"), "rating_nulo"),
        (F.col("_rating").isNull(), "rating_tipo_invalido"),
        ((F.col("_rating") < 1) | (F.col("_rating") > 5), "rating_fora_da_faixa"),
        (_vazio("text"), "text_nulo"),
    )
    validos, rejeitados = _separar(t, motivo, COLS_REVIEWS, "reviews")
    unicos, duplicados = _deduplicar(validos, "review_id", ["_pid", "_rating", "text"], "reviews", COLS_REVIEWS)
    ids = F.broadcast(produtos_silver.select(F.col("product_id").alias("_ok")))
    com_produto = unicos.join(ids, unicos["_pid"] == F.col("_ok"), "left")
    orfaos = com_produto.where(F.col("_ok").isNull()).select(
        F.lit("reviews").alias("origem"),
        F.lit("produto_inexistente").alias("motivo"),
        F.to_json(F.struct(*[F.col(c) for c in COLS_REVIEWS])).alias("registro"),
    )
    silver = com_produto.where(F.col("_ok").isNotNull()).select(
        F.col("review_id"),
        F.col("_pid").alias("product_id"),
        F.col("_rating").alias("rating"),
        F.col("text"),
    )
    return silver, rejeitados.unionByName(duplicados).unionByName(orfaos)


# ----------------------------------------------------------------------------- gold
def gold_receita_por_categoria(eventos: DataFrame, produtos: DataFrame) -> DataFrame:
    """Mesma regra do estágio sql: soma de price dos purchase, por category."""
    return (
        eventos.where(F.col("event_type") == "purchase")
        .join(produtos.select("product_id", "category"), "product_id")
        .groupBy("category")
        .agg(
            F.round(F.sum("price"), 2).alias("revenue"),
            F.count(F.lit(1)).alias("n_compras"),
            F.round(F.avg("price"), 2).alias("ticket_medio"),
        )
        .orderBy("category")
    )


def gold_funil_por_categoria(eventos: DataFrame, produtos: DataFrame) -> DataFrame:
    base = eventos.join(produtos.select("product_id", "category"), "product_id")
    return (
        base.groupBy("category")
        .agg(
            F.sum(F.when(F.col("event_type") == "view", 1).otherwise(0)).alias("views"),
            F.sum(F.when(F.col("event_type") == "add_to_cart", 1).otherwise(0)).alias("add_to_cart"),
            F.sum(F.when(F.col("event_type") == "purchase", 1).otherwise(0)).alias("purchases"),
        )
        .withColumn(
            "taxa_conversao",
            F.round(F.when(F.col("views") > 0, F.col("purchases") / F.col("views")).otherwise(F.lit(0.0)), 4),
        )
        .orderBy("category")
    )


def gold_fato_eventos(eventos: DataFrame, produtos: DataFrame) -> DataFrame:
    return eventos.join(produtos.select("product_id", "category", "brand"), "product_id").select(
        "event_id", "user_id", "product_id", "category", "brand", "event_type", "price", "event_ts"
    )


# ----------------------------------------------------------------------------- orquestração
def processar(spark: SparkSession, raw: str, silver: str, gold: str, quarentena: str, com_fato: bool = True) -> dict:
    prod_s, prod_q = silver_produtos(ler_produtos(spark, raw))
    prod_s.write.mode("overwrite").parquet(f"{silver}/products")
    prod_s = spark.read.parquet(f"{silver}/products")

    ev_s, ev_q = silver_eventos(ler_eventos(spark, raw), prod_s)
    ev_s.write.mode("overwrite").parquet(f"{silver}/events")
    ev_s = spark.read.parquet(f"{silver}/events")

    rv_s, rv_q = silver_reviews(ler_reviews(spark, raw), prod_s)
    rv_s.write.mode("overwrite").parquet(f"{silver}/reviews")

    (prod_q.unionByName(ev_q).unionByName(rv_q)
        .write.mode("overwrite").partitionBy("origem").parquet(quarentena))

    gold_receita_por_categoria(ev_s, prod_s).coalesce(1).write.mode("overwrite").parquet(f"{gold}/receita_por_categoria")
    gold_funil_por_categoria(ev_s, prod_s).coalesce(1).write.mode("overwrite").parquet(f"{gold}/funil_por_categoria")
    if com_fato:
        fato = gold_fato_eventos(ev_s, prod_s)
        fato.write.mode("overwrite").parquet(f"{gold}/fato_eventos_plano")
        fato.write.mode("overwrite").partitionBy("event_type").parquet(f"{gold}/fato_eventos_particionado")

    esquema_q = StructType(
        [StructField("motivo", StringType()), StructField("registro", StringType()), StructField("origem", StringType())]
    )
    q = spark.read.schema(esquema_q).parquet(quarentena)  # pasta pode estar vazia (raw sem defeitos)
    resumo = {
        "events_silver": ev_s.count(),
        "products_silver": prod_s.count(),
        "reviews_silver": spark.read.parquet(f"{silver}/reviews").count(),
        "quarentena_total": q.count(),
        "quarentena_por_motivo": {
            f"{r['origem']}:{r['motivo']}": r["n"]
            for r in q.groupBy("origem", "motivo").agg(F.count(F.lit(1)).alias("n")).collect()
        },
    }
    return resumo


def _args(argv=None):
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--bucket")
    p.add_argument("--raw")
    p.add_argument("--silver")
    p.add_argument("--gold")
    p.add_argument("--quarentena")
    p.add_argument("--sem-fato", action="store_true", help="não grava as tabelas fato_eventos_*")
    args, _desconhecidos = p.parse_known_args(argv)  # o Glue acrescenta --JOB_NAME etc.
    if args.bucket:
        b = f"s3://{args.bucket}"
        args.raw = args.raw or f"{b}/raw"
        args.silver = args.silver or f"{b}/silver"
        args.gold = args.gold or f"{b}/gold"
        args.quarentena = args.quarentena or f"{b}/quarentena"
    faltando = [n for n in ("raw", "silver", "gold", "quarentena") if not getattr(args, n)]
    if faltando:
        p.error("informe --bucket ou todos os caminhos: faltam " + ", ".join(faltando))
    return args


def main(argv=None) -> int:
    a = _args(argv)
    spark = (
        SparkSession.builder.appName("mercadofacil-etl")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    resumo = processar(spark, a.raw, a.silver, a.gold, a.quarentena, com_fato=not a.sem_fato)
    print("[etl] resumo:", resumo, file=sys.stderr)
    return 0


if __name__ == "__main__":
    codigo = main()
    if codigo:  # o Glue trata qualquer SystemExit, até o de código 0, como falha
        raise SystemExit(codigo)
