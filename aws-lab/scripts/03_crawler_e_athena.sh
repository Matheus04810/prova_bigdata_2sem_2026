#!/usr/bin/env bash
# Roda o crawler da gold e consulta no Athena, mostrando bytes escaneados e tempo de cada consulta.
# Uso: ./03_crawler_e_athena.sh <bucket> [banco] [crawler]
set -euo pipefail
BUCKET="${1:?informe o bucket}"; DB="${2:-mercadofacil}"; CRAWLER="${3:-mercadofacil-gold-crawler}"
SAIDA="s3://${BUCKET}/athena-results/"

aws glue start-crawler --name "${CRAWLER}"
until [ "$(aws glue get-crawler --name "${CRAWLER}" --query Crawler.State --output text)" = "READY" ]; do
  echo "$(date '+%T') crawler em execução..."; sleep 15
done
aws glue get-tables --database-name "${DB}" --query 'TableList[].Name' --output text

consulta() {  # $1 = rótulo, $2 = SQL
  local id estado
  id="$(aws athena start-query-execution --query-string "$2" --query-execution-context "Database=${DB}" \
        --result-configuration "OutputLocation=${SAIDA}" --query QueryExecutionId --output text)"
  while true; do
    estado="$(aws athena get-query-execution --query-execution-id "${id}" --query QueryExecution.Status.State --output text)"
    [ "${estado}" = "SUCCEEDED" ] && break
    [ "${estado}" = "FAILED" ] || [ "${estado}" = "CANCELLED" ] && { echo "$1: ${estado}"; return 1; }
    sleep 2
  done
  echo "--- $1 ($(date '+%F %T'))"
  aws athena get-query-results --query-execution-id "${id}" --query 'ResultSet.Rows[].Data[].VarCharValue' --output text
  aws athena get-query-execution --query-execution-id "${id}" \
    --query 'QueryExecution.Statistics.{BytesEscaneados:DataScannedInBytes,MsMotor:EngineExecutionTimeInMillis,MsTotal:TotalExecutionTimeInMillis}'
}

consulta "gold: receita por categoria" "SELECT category, revenue, n_compras FROM receita_por_categoria ORDER BY category"
consulta "gold: funil por categoria" "SELECT * FROM funil_por_categoria ORDER BY category"
# Mesma pergunta sobre a MESMA tabela em duas organizações físicas (ver nuvem.md, seção 3)
PERGUNTA="SELECT category, ROUND(SUM(price), 2) AS receita FROM %s WHERE event_type = 'purchase' GROUP BY category ORDER BY category"
consulta "fato plano (sem partição)" "$(printf "${PERGUNTA}" fato_eventos_plano)"
consulta "fato particionado por event_type" "$(printf "${PERGUNTA}" fato_eventos_particionado)"
