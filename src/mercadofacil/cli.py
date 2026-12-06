"""Interface de Execução: ``./run.sh <estagio> --input X --output Y``."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ESTAGIOS = ("wordcount", "stream", "nosql", "rdd", "sql", "ml", "nlp", "dw", "viz", "pipeline", "api")


def _erro(msg: str, codigo: int = 2) -> int:
    print(f"[mercadofacil] erro: {msg}", file=sys.stderr)
    return codigo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="run.sh", add_help=True)
    parser.add_argument("estagio")
    parser.add_argument("--input", dest="entrada")
    parser.add_argument("--output", dest="saida")
    parser.add_argument("--port", dest="porta", type=int, default=8000)
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return int(e.code) if isinstance(e.code, int) else 2

    if args.estagio not in ESTAGIOS:
        return _erro(f"estágio desconhecido: {args.estagio} (válidos: {', '.join(ESTAGIOS)})")
    if not args.entrada:
        return _erro("--input é obrigatório")
    if not Path(args.entrada).exists():
        return _erro(f"entrada inexistente: {args.entrada}")
    if args.estagio != "api" and not args.saida:
        return _erro("--output é obrigatório")

    try:
        if args.estagio == "wordcount":
            from . import wordcount as m
        elif args.estagio == "stream":
            from . import stream as m
        elif args.estagio == "nosql":
            from . import nosql as m
        elif args.estagio == "rdd":
            from . import rdd as m
        elif args.estagio == "sql":
            from . import sql as m
        elif args.estagio == "ml":
            from . import ml as m
        elif args.estagio == "nlp":
            from . import nlp as m
        elif args.estagio == "dw":
            from . import dw as m
        elif args.estagio == "viz":
            from . import viz as m
        elif args.estagio == "pipeline":
            from . import pipeline as m
        else:
            from . import api as m
            m.executar(args.entrada, args.porta)
            return 0
        m.executar(args.entrada, args.saida)
        return 0
    except Exception as exc:  # qualquer falha vira código de saída != 0
        return _erro(f"falha no estágio {args.estagio}: {type(exc).__name__}: {exc}", 1)
