#!/usr/bin/env bash
# Roda o job ETL localmente (no container) sobre um volume pequeno, com e sem defeitos.
# Uso, na raiz do repositório:  ./aws-lab/scripts/rodar_job_local.sh [volume]   (padrão 20000)
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VOLUME="${1:-20000}"
BASE="${RAIZ}/aws-lab/data/local"
rm -rf "${BASE}"; mkdir -p "${BASE}"

python3 "${RAIZ}/gerar_dados.py" --modo escala --seed 42 --volume "${VOLUME}" \
  --saida "${BASE}/raw-limpo" --formatos events.jsonl products.json reviews.jsonl

echo "== 1) raw limpo: nada deve ir para a quarentena =="
python3 "${RAIZ}/aws-lab/job/etl_glue.py" --raw "${BASE}/raw-limpo" --silver "${BASE}/limpo/silver" \
  --gold "${BASE}/limpo/gold" --quarentena "${BASE}/limpo/quarentena"
python3 "${RAIZ}/aws-lab/scripts/conferir_local.py" --raw "${BASE}/raw-limpo" --saida "${BASE}/limpo"

echo "== 2) raw com defeitos injetados: quarentena deve bater com esperado.json =="
python3 "${RAIZ}/aws-lab/scripts/sujar_dados.py" --raw "${BASE}/raw-limpo" --saida "${BASE}/raw-sujo"
python3 "${RAIZ}/aws-lab/job/etl_glue.py" --raw "${BASE}/raw-sujo" --silver "${BASE}/sujo/silver" \
  --gold "${BASE}/sujo/gold" --quarentena "${BASE}/sujo/quarentena"
python3 "${RAIZ}/aws-lab/scripts/conferir_local.py" --raw "${BASE}/raw-limpo" --saida "${BASE}/sujo" \
  --esperado "${BASE}/raw-sujo/esperado.json"
