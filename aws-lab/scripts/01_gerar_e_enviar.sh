#!/usr/bin/env bash
# Gera o dataset em escala e envia, sem alteração, para s3://<bucket>/raw/.
# Uso: ./01_gerar_e_enviar.sh <bucket> [volume]    (use um volume pequeno na primeira vez)
set -euo pipefail
BUCKET="${1:?informe o bucket}"; VOLUME="${2:-5000000}"
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DEST="${RAIZ}/aws-lab/data/escala"
python3 "${RAIZ}/gerar_dados.py" --modo escala --seed 42 --volume "${VOLUME}" --saida "${DEST}"
aws s3 cp "${DEST}" "s3://${BUCKET}/raw/" --recursive
aws s3 ls "s3://${BUCKET}/raw/" --recursive --human-readable --summarize
date
