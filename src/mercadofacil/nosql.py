"""Estágio nosql: catálogo como coleção de documentos + agregação estilo MongoDB.

Modelo: um documento por produto (autocontido, sem junções), com índice
secundário por ``category``. A contagem é uma consulta de agregação
(``$group`` com ``$sum``) sobre a coleção, no estilo do pipeline do MongoDB.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from .comum import escrever_json, log

CAMPOS = ("product_id", "category", "brand", "price", "title")


# ---------------------------------------------------------------- parser/printer
def parse(texto: str) -> list[dict]:
    """Lê o catálogo (array JSON) e normaliza tipos e ordem dos campos."""
    dados = json.loads(texto)
    return [
        {
            "product_id": int(p["product_id"]),
            "category": p["category"],
            "brand": p["brand"],
            "price": float(p["price"]),
            "title": p["title"],
        }
        for p in dados
    ]


def imprimir(catalogo: list[dict]) -> str:
    """Serializa o catálogo mantendo a ordem de campos e dos registros."""
    ordenado = [{c: p[c] for c in CAMPOS} for p in catalogo]
    return json.dumps(ordenado, ensure_ascii=False, indent=2) + "\n"


# ---------------------------------------------------------------- documento
class Colecao:
    """Coleção de documentos em memória com índices secundários."""

    def __init__(self) -> None:
        self.docs: dict[int, dict] = {}
        self.indices: dict[str, dict[Any, set[int]]] = {}

    def criar_indice(self, campo: str) -> None:
        idx: dict[Any, set[int]] = defaultdict(set)
        for _id, doc in self.docs.items():
            idx[doc[campo]].add(_id)
        self.indices[campo] = idx

    def inserir(self, doc: dict) -> None:
        self.docs[doc["product_id"]] = doc
        for campo, idx in self.indices.items():
            idx[doc[campo]].add(doc["product_id"])

    def agregar(self, pipeline: list[dict]) -> list[dict]:
        """Suporta o estágio ``$group`` com ``$sum``."""
        docs = list(self.docs.values())
        for estagio in pipeline:
            if "$group" not in estagio:
                raise ValueError(f"estágio não suportado: {list(estagio)}")
            spec = estagio["$group"]
            campo = spec["_id"].lstrip("$")
            grupos: dict[Any, dict] = {}
            for d in docs:
                g = grupos.setdefault(d[campo], {"_id": d[campo]})
                for nome, expr in spec.items():
                    if nome == "_id":
                        continue
                    inc = expr["$sum"]
                    valor = inc if isinstance(inc, (int, float)) else d[inc.lstrip("$")]
                    g[nome] = g.get(nome, 0) + valor
            docs = list(grupos.values())
        return docs


def contar_por_categoria(catalogo: list[dict]) -> dict[str, int]:
    col = Colecao()
    col.criar_indice("category")
    for p in catalogo:
        col.inserir(p)
    saida = col.agregar([{"$group": {"_id": "$category", "quantidade": {"$sum": 1}}}])
    return {r["_id"]: r["quantidade"] for r in sorted(saida, key=lambda r: r["_id"])}


def executar(input_path: str, output_path: str) -> None:
    catalogo = parse(Path(input_path).read_text(encoding="utf-8"))
    resultado = contar_por_categoria(catalogo)
    escrever_json(output_path, resultado)
    log(f"nosql: {len(catalogo)} produtos em {len(resultado)} categorias")
