"""Estágio dw: top 5 categorias por receita, com rank."""
from __future__ import annotations

from decimal import Decimal

from .comum import escrever_csv, ler_csv, log


def top_categorias(linhas: list[dict], n: int = 5) -> list[tuple[str, str, int]]:
    itens = [(l["category"], Decimal(l["revenue"])) for l in linhas]
    itens.sort(key=lambda x: (-x[1], x[0]))
    return [(cat, f"{rev:.2f}", i) for i, (cat, rev) in enumerate(itens[:n], start=1)]


def executar(input_path: str, output_path: str) -> None:
    saida = top_categorias(ler_csv(input_path))
    escrever_csv(output_path, ["category", "revenue", "rank"], saida)
    log(f"dw: {len(saida)} categorias ranqueadas")
