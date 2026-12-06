# Evidências da execução no Learner Lab

**Esta pasta precisa dos prints reais da sua execução.** Eles não podem ser gerados fora do Lab.
Cada print deve ter conta, chaves e tokens mascarados, data e hora visíveis, e `us-east-1`.

| # | Arquivo sugerido | O que mostrar |
|---|---|---|
| 1 | `01-sts.png` | `aws sts get-caller-identity` (sessão `LabRole` ou `voclabs`) e `date` |
| 2 | `02-apply.png` | `terraform apply` concluído (`Apply complete!` e os outputs) |
| 3 | `03-s3-escala.png` | `aws s3 ls s3://<bucket>/raw/ --recursive --human-readable --summarize` (impresso por `01_gerar_e_enviar.sh`) |
| 4 | `04-glue-succeeded.png` | Console do Glue com o job em `Succeeded` ou saída de `02_rodar_job.sh` |
| 5 | `05-athena.png` | Consulta na gold com o resultado (`03_crawler_e_athena.sh` ou console) |
| 6 | `06-destroy.png` | `terraform destroy` concluído (`Destroy complete!`) |

Também guarde os prints dos bytes escaneados e tempos das duas consultas da comparação de layouts (`nuvem.md`, seção 3).
