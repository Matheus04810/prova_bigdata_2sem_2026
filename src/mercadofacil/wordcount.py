"""Estágio wordcount: MapReduce com as fases explícitas.

Fases (como no Hadoop): divisão da entrada em *splits* -> map -> combine
(local a cada split) -> shuffle/sort (particiona por chave) -> reduce.
"""
from __future__ import annotations

import zlib
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Iterator

from .comum import escrever_csv, log

LINHAS_POR_SPLIT = 1000
NUM_REDUCERS = 2


def dividir_em_splits(linhas: list[str], tamanho: int = LINHAS_POR_SPLIT) -> list[list[str]]:
    """Input split: cada split vira uma tarefa map independente."""
    return [linhas[i : i + tamanho] for i in range(0, len(linhas), tamanho)]


def fase_map(split: Iterable[str]) -> Iterator[tuple[str, int]]:
    """map(linha) -> (palavra, 1), com palavra = token de str.split()."""
    for linha in split:
        for palavra in linha.split():
            yield palavra, 1


def fase_combine(pares: Iterable[tuple[str, int]]) -> dict[str, int]:
    """Combiner: soma local por palavra, para reduzir o tráfego do shuffle."""
    parcial: dict[str, int] = defaultdict(int)
    for palavra, n in pares:
        parcial[palavra] += n
    return parcial


def particao(palavra: str, n_reducers: int = NUM_REDUCERS) -> int:
    """Partitioner determinístico (hash CRC32, não o hash() aleatório do Python)."""
    return zlib.crc32(palavra.encode("utf-8")) % n_reducers


def fase_shuffle(saidas_map: list[dict[str, int]], n_reducers: int = NUM_REDUCERS):
    """Shuffle & sort: agrupa por chave e envia cada chave ao seu reducer."""
    particoes: list[dict[str, list[int]]] = [defaultdict(list) for _ in range(n_reducers)]
    for saida in saidas_map:
        for palavra, n in saida.items():
            particoes[particao(palavra, n_reducers)][palavra].append(n)
    return [dict(sorted(p.items())) for p in particoes]


def fase_reduce(particao_chaves: dict[str, list[int]]) -> dict[str, int]:
    """reduce(palavra, [n1, n2, ...]) -> soma."""
    return {palavra: sum(ns) for palavra, ns in particao_chaves.items()}


def contar(linhas: list[str]) -> list[tuple[str, int]]:
    splits = dividir_em_splits(linhas)
    saidas_map = [fase_combine(fase_map(s)) for s in splits]
    reducers = fase_shuffle(saidas_map)
    total: dict[str, int] = {}
    for r in reducers:
        total.update(fase_reduce(r))
    # count decrescente; empate por word crescente
    return sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))


def executar(input_path: str, output_path: str) -> None:
    linhas = Path(input_path).read_text(encoding="utf-8").splitlines()
    resultado = contar(linhas)
    escrever_csv(output_path, ["word", "count"], resultado)
    log(f"wordcount: {len(resultado)} palavras distintas")
