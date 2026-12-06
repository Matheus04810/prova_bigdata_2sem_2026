# Nuvem (AWS Academy Learner Lab, `us-east-1`)

> **Estado deste documento.** Código, Terraform e scripts estão prontos. As partes que
> dependem de executar no Learner Lab (medições do Glue, bytes escaneados e tempos do Athena,
> evidências 1 a 6) estão marcadas com **[PREENCHER]** e só podem ser completadas após a execução.
> Nenhum número medido na AWS foi inventado aqui.

## 0. O que foi preciso contornar no Learner Lab

| Restrição | Como foi contornada |
|---|---|
| `aws_s3_bucket` é bloqueado por SCP | Bucket criado com a AWS CLI por `null_resource` + `local-exec` (`aws s3api create-bucket` e bloqueio de acesso público). No `destroy`, o provisioner `when = destroy` executa `aws s3 rb --force`, que esvazia e remove o bucket. Os objetos enviados depois (`aws_s3_object`) também ficam cobertos pelo `--force`. |
| Não é possível criar roles/policies IAM | Job e crawler usam a `LabRole` por ARN (variável `lab_role_arn`); nenhum recurso IAM é criado. |
| Credenciais temporárias que expiram | Nunca versionadas (`aws-lab/.gitignore` ignora `*.tfvars`, estado e credenciais); `aws configure` com os valores de *AWS Details*, incluindo o `aws_session_token`. |
| Sessão de ~4 h | Ordem de trabalho: volume pequeno primeiro, depois completo, e `./scripts/99_destroy.sh` ao fim de cada sessão. |

## 1. Reprodução (do zero ao `destroy`)

Pré-requisitos: Terraform 1.5+, AWS CLI v2 e o container deste repositório (ou Python 3.10 com `requirements.txt`).

```bash
# 0. credenciais do Learner Lab (AWS Details -> Show); confira a identidade e a região
export AWS_DEFAULT_REGION=us-east-1
aws configure set aws_access_key_id <...>; aws configure set aws_secret_access_key <...>; aws configure set aws_session_token <...>
aws sts get-caller-identity                       # evidência 1

# 1. infraestrutura
cd aws-lab/infra
cp terraform.tfvars.example terraform.tfvars      # edite lab_role_arn e bucket_name (ARN em AWS Details)
terraform init
terraform fmt -check && terraform validate
terraform plan
terraform apply                                   # evidência 2
cd ..

# 2. dataset em escala -> raw/ (primeiro com volume pequeno, depois completo)
./scripts/01_gerar_e_enviar.sh <bucket> 50000     # teste
./scripts/01_gerar_e_enviar.sh <bucket>           # 5.000.000 eventos; evidência 3 (--summarize)

# 3. ETL (raw -> silver -> gold) e catálogo
./scripts/02_rodar_job.sh                         # evidência 4 (SUCCEEDED)
./scripts/03_crawler_e_athena.sh <bucket>         # evidência 5 e comparação da seção 3

# 4. limpeza ao fim de CADA sessão
./scripts/99_destroy.sh                           # evidência 6
```

Teste local do job, sem AWS (no container construído do `Dockerfile`):

```bash
docker build -t mercadofacil .
docker run --rm -v "$PWD":/app -w /app mercadofacil ./aws-lab/scripts/rodar_job_local.sh 20000
```

Verificações de formatação/validação feitas sem a AWS: `terraform fmt -check`, `terraform validate` e `terraform plan` (este
último pede credenciais). **[PREENCHER]** com a data em que foram rodados.

## 2. Custo e dimensionamento

### Tipo e número de workers

- **Glue 4.0 (Spark 3.3), `glueetl`, `G.1X`** (1 DPU = 4 vCPU e 16 GB). O dataset em escala tem ≈ 840 MB de JSON
  (`events.jsonl` 624 MiB), e o gargalo é a partida do job (minutos), não o dado. `G.1X` é o menor worker de uso geral.
- **2 workers** (o mínimo aceito para `G.1X`: 1 driver + 1 executor). Mais workers aumentam o custo em DPU-hora sem reduzir o tempo
  de um dataset desse tamanho. A 5 M linhas, o `groupBy`/`join` do job cabe em um executor de 16 GB.
- Para 1 TB por base o cálculo muda (abaixo): ≈ 50 workers.
- **Medição no Lab [PREENCHER]:** tempo de execução (`ExecutionTime`) e DPU-segundos do `02_rodar_job.sh`, para volume
  pequeno e completo, com a mesma saída de `get-job-run`.

### Custo de ponta a ponta para 1 TB em cada base (eventos, produtos, reviews e features)

Preços (região `us-east-1`):

| Item | Preço unitário | Fonte e data de consulta |
|---|---|---|
| Glue ETL (Spark) | US$ 0,44 por DPU-hora | [aws.amazon.com/glue/pricing](https://aws.amazon.com/glue/pricing/), consultado em 05/12/2026 (página sem região explícita) |
| Glue Crawler | US$ 0,44 por DPU-hora | mesma página e data |
| Glue Data Catalog | 1 M de objetos e 1 M de requisições grátis por mês | mesma página e data |
| Athena | US$ 5,00 por TB escaneado (mínimo de 10 MB por consulta) | [aws.amazon.com/athena/pricing](https://aws.amazon.com/athena/pricing/), consultado em 05/12/2026 (exemplos da página; região não explícita) |
| S3 Standard | US$ 0,023 por GB-mês | valor de lista público **não confirmado nesta consulta** (a tabela da página não foi extraída); conferir em calculator.aws antes de usar |

Premissas (todas ajustáveis; a medição real do Lab deve substituir a vazão):

1. 4 bases de 1 TB (1 TB = 1.024 GB). `features` é derivada de `events` e não é lida pelo job; o job lê 3 bases em JSON = 3.072 GB.
2. **Vazão do Glue: 30 GB por DPU-hora** (leitura de JSON, validação, deduplicação e escrita em Parquet). **É uma premissa, não uma medição.** Para
   calibrar, usar a medição da seção anterior descontando a partida do job, porque a execução pequena superestima o custo por GB.
3. Frequência: reprocessamento completo semanal (4 por mês).
4. Armazenamento: `raw` 4.096 GB; `silver` Parquet ≈ 25% do JSON = 768 GB; `gold` com as duas organizações da fato ≈ 307 GB cada = 614 GB; as outras tabelas gold são desprezíveis. Total 5.478 GB.
5. Crawler: 4 execuções/mês, 2 DPU, 10 minutos cobrados por execução. Catálogo: abaixo da faixa grátis.
6. Athena: 100 consultas/mês sobre a fato e 2.000 consultas pequenas nas tabelas gold (mínimo 10 MB). A consulta
   lê as colunas `category` e `price` (≈ 20% dos bytes) e filtra `event_type = 'purchase'` (≈ 10% das linhas). No formato plano lê ≈ 30% dos bytes (inclui `event_type`).

| Etapa | Conta | Custo mensal |
|---|---|---:|
| S3 (armazenamento) | 5.478 GB × US$ 0,023 | US$ 125,99 |
| Glue ETL | 3.072 GB ÷ 30 GB/DPU-h = 102,4 DPU-h × US$ 0,44 = US$ 45,06 por execução × 4 | US$ 180,22 |
| Glue Crawler | 4 × 2 DPU × (10/60 h) × US$ 0,44 | US$ 0,59 |
| Data Catalog | dentro da faixa grátis | US$ 0,00 |
| Athena, fato particionada | 100 × (307 GB × 10% × 20% = 6,1 GB) ≈ 0,6 TB × US$ 5 | US$ 3,00 |
| Athena, tabelas gold | 2.000 × 10 MB ≈ 20 GB | US$ 0,10 |
| **Total** | | **≈ US$ 310 por mês** |

(Se a fato fosse consultada só no formato plano: 100 × 92,1 GB ≈ 9 TB, US$ 44,97 por mês, ou seja, 15 vezes mais caro.)

**O que domina:** Glue (≈ 58%) e armazenamento (≈ 41%); Athena e catálogo são marginais *porque* a gold é pequena e a fato é particionada.

**O que mudaria para reduzir o custo:**
(1) processamento **incremental** (só dados novos por dia) em vez de reprocessar tudo toda semana, o que corta o Glue na proporção do
volume novo; (2) manter **uma só organização da fato** (a particionada) e não gravar `features` (derivável); (3) política de ciclo de vida do `raw`
(arquivar ou mover para classe de armazenamento mais barata, verificando o preço atual); (4) compactar arquivos pequenos para reduzir requisições e tempo; (5) usar a
classe de execução flexível do Glue para cargas sem urgência (verificar preço vigente). Para dimensionar o número de workers, com 102,4 DPU-h e meta de ≈ 2 h
de execução, usar ≈ 51 workers `G.1X` (arredondando, 50 ⇒ 2,05 h), mesmo custo em DPU-hora e menor tempo.

## 3. Organização física dos dados (Athena)

Mesma tabela lógica (`fato_eventos`: `event_id`, `user_id`, `product_id`, `category`, `brand`, `event_type`, `price`, `event_ts`), gravada pelo job de duas formas:

| | `fato_eventos_plano` | `fato_eventos_particionado` |
|---|---|---|
| Layout | Parquet sem partição | Parquet particionado por `event_type` (`event_type=view/`, `add_to_cart/`, `purchase/`) |
| Consulta de teste | `SELECT category, ROUND(SUM(price),2) FROM <tabela> WHERE event_type='purchase' GROUP BY category` | idem |
| Bytes escaneados | **[PREENCHER]** | **[PREENCHER]** |
| Tempo de motor (ms) | **[PREENCHER]** | **[PREENCHER]** |

`./scripts/03_crawler_e_athena.sh` imprime `DataScannedInBytes` e `EngineExecutionTimeInMillis` das duas consultas
(prints para `evidencias/`).

**Por que a diferença ocorre (a explicar com os números medidos):** no layout plano o Athena lê as colunas `event_type`, `price` e `category`
de todos os arquivos e só então filtra as linhas; no particionado, o filtro `event_type = 'purchase'` vira *partition pruning*: só o
diretório `event_type=purchase/` é listado e lido (≈ 10% das linhas, pois `purchase` pesa 1/10 nos dados), e a coluna de partição
nem é lida dos arquivos. Em ambos o formato colunar já poupa as colunas não usadas. Como o Athena cobra por byte escaneado, o menor
volume escaneado reduz custo e tempo. Em um volume pequeno a diferença de tempo pode ser invertida ou irrelevante
(sobrecarga de planejamento e de listar partições maior que a leitura); por isso comparar também com o volume completo.
Limitação: particionar por coluna de baixa cardinalidade (3 valores) rende pouco para consultas que não filtram `event_type`.

## 4. IAM de menor privilégio (descrição; nada é criado no Lab)

Em produção, uma role de execução do Glue para este pipeline teria apenas:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "LerRaw", "Effect": "Allow", "Action": ["s3:GetObject"],
     "Resource": "arn:aws:s3:::<bucket>/raw/*"},
    {"Sid": "LerScript", "Effect": "Allow", "Action": ["s3:GetObject"],
     "Resource": "arn:aws:s3:::<bucket>/scripts/*"},
    {"Sid": "EscreverCamadas", "Effect": "Allow",
     "Action": ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"],
     "Resource": ["arn:aws:s3:::<bucket>/silver/*", "arn:aws:s3:::<bucket>/gold/*",
                  "arn:aws:s3:::<bucket>/quarentena/*", "arn:aws:s3:::<bucket>/tmp/*"]},
    {"Sid": "Listar", "Effect": "Allow", "Action": ["s3:ListBucket", "s3:GetBucketLocation"],
     "Resource": "arn:aws:s3:::<bucket>"},
    {"Sid": "Catalogo", "Effect": "Allow",
     "Action": ["glue:GetDatabase", "glue:GetTable", "glue:GetTables", "glue:CreateTable",
                "glue:UpdateTable", "glue:GetPartitions", "glue:BatchCreatePartition"],
     "Resource": ["arn:aws:glue:us-east-1:<conta>:catalog",
                  "arn:aws:glue:us-east-1:<conta>:database/mercadofacil",
                  "arn:aws:glue:us-east-1:<conta>:table/mercadofacil/*"]},
    {"Sid": "Logs", "Effect": "Allow",
     "Action": ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"],
     "Resource": "arn:aws:logs:us-east-1:<conta>:log-group:/aws-glue/*"}
  ]
}
```

- **Leitura só em `raw/`** e **escrita só em `silver/`, `gold/`, `quarentena/`**: um erro no job não consegue sobrescrever o dado bruto.
- Sem `s3:*` nem `Resource: "*"`; a `trust policy` permite apenas `glue.amazonaws.com` assumir a role.
- Crawler e job podem usar roles separadas (o crawler só lê `gold/`). Analistas do Athena recebem uma role de leitura da gold e do catálogo, sem acesso a `raw/`.
- Criptografia (SSE-S3 ou KMS) e *bucket policy* exigindo TLS; revisar permissões com o IAM Access Analyzer.
- A `LabRole` do Lab é muito mais ampla do que isso; por isso o IAM acima é descritivo.

## 5. Bônus

Não aplicado. Os serviços ativos em *AWS Details* do seu Lab não foram verificados.

## 6. Evidências

Ver `evidencias/LEIAME.md` (lista dos 6 prints necessários, com o comando de cada um).
