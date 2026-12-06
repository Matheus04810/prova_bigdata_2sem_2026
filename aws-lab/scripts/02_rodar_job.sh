#!/usr/bin/env bash
# Inicia o Glue Job e espera terminar. Uso: ./02_rodar_job.sh [nome-do-job]
set -euo pipefail
JOB="${1:-mercadofacil-etl}"
RUN_ID="$(aws glue start-job-run --job-name "${JOB}" --query JobRunId --output text)"
echo "JobRunId=${RUN_ID}"
while true; do
  ESTADO="$(aws glue get-job-run --job-name "${JOB}" --run-id "${RUN_ID}" --query JobRun.JobRunState --output text)"
  echo "$(date '+%F %T') ${ESTADO}"
  case "${ESTADO}" in
    SUCCEEDED) break ;;
    FAILED|ERROR|TIMEOUT|STOPPED) aws glue get-job-run --job-name "${JOB}" --run-id "${RUN_ID}" --query JobRun.ErrorMessage; exit 1 ;;
  esac
  sleep 20
done
aws glue get-job-run --job-name "${JOB}" --run-id "${RUN_ID}" \
  --query 'JobRun.{Estado:JobRunState,SegundosExecucao:ExecutionTime,DPUsSegundos:DPUSeconds,Workers:NumberOfWorkers,Tipo:WorkerType}'
