"""Utilitários compartilhados: leitura/escrita de arquivos e sessão Spark."""
from __future__ import annotations

import csv
import json
import os
import sys
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Iterator, Sequence


def log(msg: str) -> None:
    print(f"[mercadofacil] {msg}", file=sys.stderr, flush=True)


def centavos_para_texto(centavos: int) -> str:
    """Converte centavos inteiros em texto com exatamente 2 casas decimais."""
    return f"{Decimal(centavos) / Decimal(100):.2f}"


def ler_jsonl(caminho: str | Path) -> Iterator[dict]:
    with Path(caminho).open("r", encoding="utf-8") as fh:
        for linha in fh:
            linha = linha.strip()
            if linha:
                yield json.loads(linha)


def escrever_csv(caminho: str | Path, cabecalho: Sequence[str], linhas: Iterable[Sequence]) -> None:
    """CSV UTF-8, separador ',', cabeçalho, quebra de linha '\\n', sem índice."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cabecalho)
        w.writerows(linhas)


def ler_csv(caminho: str | Path) -> list[dict]:
    with Path(caminho).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def escrever_json(caminho: str | Path, objeto) -> None:
    """JSON UTF-8 com chaves ordenadas."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(objeto, fh, ensure_ascii=False, sort_keys=True, indent=2)
        fh.write("\n")


def get_spark(nome: str = "mercadofacil"):
    """Sessão Spark local, sem UI e sem depender de rede (tudo em 127.0.0.1)."""
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    # Os workers Python do Spark precisam importar este pacote (funções dos RDDs).
    src = str(Path(__file__).resolve().parents[1])
    atual = os.environ.get("PYTHONPATH", "")
    if src not in atual.split(os.pathsep):
        os.environ["PYTHONPATH"] = src + (os.pathsep + atual if atual else "")
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[2]")
        .appName(nome)
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.default.parallelism", "4")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark
