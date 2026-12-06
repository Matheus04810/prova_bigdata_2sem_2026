"""Estágio viz: dataset do dashboard com participação percentual."""
from __future__ import annotations

from .comum import escrever_csv, ler_csv, log


def montar(linhas: list[dict]) -> list[tuple[str, str, int, str]]:
    total = sum(float(l["revenue"]) for l in linhas)
    saida = []
    for l in linhas:
        rev = float(l["revenue"])
        pct = rev / total * 100 if total else 0.0
        saida.append((l["category"], f"{rev:.2f}", int(l["rank"]), f"{pct:.2f}"))
    saida.sort(key=lambda x: x[2])
    return saida


def executar(input_path: str, output_path: str) -> None:
    saida = montar(ler_csv(input_path))
    escrever_csv(output_path, ["category", "revenue", "rank", "pct_share"], saida)
    log(f"viz: {len(saida)} linhas")
