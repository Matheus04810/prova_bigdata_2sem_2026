#!/usr/bin/env bash
# Interface de Execução: ./run.sh <estagio> --input <entrada> --output <saida>
# Funciona a partir de qualquer diretório.
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${RAIZ}/src${PYTHONPATH:+:${PYTHONPATH}}"
export PYTHONDONTWRITEBYTECODE=1
exec "${PYTHON:-python3}" -m mercadofacil "$@"
