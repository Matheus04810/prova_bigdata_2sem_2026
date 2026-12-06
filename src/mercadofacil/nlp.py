"""Estágio nlp: contagem de tokens e sentimento por léxico."""
from __future__ import annotations

from .comum import escrever_csv, ler_jsonl, log

POSITIVOS = frozenset(
    "excelente adorei recomendo otima rapida satisfeito perfeito funcionou bem "
    "gostei muito bastante super qualidade".split()
)
NEGATIVOS = frozenset("pessimo quebrou nao ruim defeito horrivel decepcionado fraco perda".split())


def classificar(tokens: list[str]) -> str:
    pos = sum(1 for t in tokens if t in POSITIVOS)
    neg = sum(1 for t in tokens if t in NEGATIVOS)
    if pos > neg:
        return "pos"
    if neg > pos:
        return "neg"
    return "neu"


def processar(reviews: list[dict]) -> list[tuple[str, int, str]]:
    linhas = []
    for r in reviews:
        tokens = r["text"].split()
        linhas.append((r["review_id"], len(tokens), classificar(tokens)))
    linhas.sort(key=lambda x: x[0])
    return linhas


def executar(input_path: str, output_path: str) -> None:
    linhas = processar(list(ler_jsonl(input_path)))
    escrever_csv(output_path, ["review_id", "tokens", "sentiment"], linhas)
    log(f"nlp: {len(linhas)} reviews classificadas")
