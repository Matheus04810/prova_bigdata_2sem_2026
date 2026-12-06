# Nuvem (AWS Academy Learner Lab, `us-east-1`)

> **Estado deste documento.** Execução feita no AWS Academy Learner Lab em 06/12/2026 (`us-east-1`), com
> `terraform apply` e `destroy` concluídos. As medições abaixo são reais e vêm das saídas dos scripts
> (prints em `evidencias/`). As estimativas de 1 TB por base são extrapolações declaradas.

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
# O gerador precisa de pandas/pyarrow, que estão no container (não no WSL). Volume pequeno primeiro:
docker run --rm --memory=5g -v "$PWD":/app -w /app mercadofacil python gerar_dados.py --modo escala --seed 42 --volume 50000 --saida aws-lab/data/escala
aws s3 cp aws-lab/data/escala s3://<bucket>/raw/ --recursive
# Volume completo (5.000.000 eventos). Só os JSON/texto, que o job lê: o gerador completo com Parquet
# estourou os 3,8 GiB de memória do WSL padrão (foi preciso .wslconfig com memory=6GB e swap=8GB).
docker run --rm --memory=5g -v "$PWD":/app -w /app mercadofacil python gerar_dados.py --modo escala --seed 42 --saida aws-lab/data/escala --formatos events.jsonl products.json reviews.jsonl titles.txt
aws s3 rm s3://<bucket>/raw/ --recursive           # remove os arquivos do teste pequeno
aws s3 cp aws-lab/data/escala s3://<bucket>/raw/ --recursive --exclude "*.parquet"
aws s3 ls s3://<bucket>/raw/ --recursive --human-readable --summarize   # evidência 3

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

Verificações sem a AWS, feitas em 05/12/2026 com a imagem `hashicorp/terraform:1.9` (Terraform 1.9.8, provider
`aws` 5.31.0): `terraform fmt -check` sem diferenças, `terraform validate` com "The configuration is valid".
O `terraform plan` (5 recursos a criar) e o `apply` foram feitos no Lab.

## 2. Custo e dimensionamento

### Tipo e número de workers

- **Glue 4.0 (Spark 3.3), `glueetl`, `G.1X`** (1 DPU = 4 vCPU e 16 GB). O dataset em escala tem ≈ 840 MB de JSON
  (`events.jsonl` 624 MiB), e o gargalo é a partida do job (minutos), não o dado. `G.1X` é o menor worker de uso geral.
- **2 workers** (o mínimo aceito para `G.1X`: 1 driver + 1 executor). Mais workers aumentam o custo em DPU-hora sem reduzir o tempo
  de um dataset desse tamanho. A 5 M linhas, o `groupBy`/`join` do job cabe em um executor de 16 GB.
- Para 1 TB por base o cálculo muda (abaixo): ≈ 50 workers.
- **Medições reais no Lab** (`G.1X`, 2 workers, saída de `get-job-run`):

| Execução | Entrada (raw JSON) | `ExecutionTime` | DPU-segundos |
|---|---|---:|---:|
| Volume pequeno (50.000 eventos) | ≈ 8 MiB | 96 s | 192 |
| Volume completo (5.000.000 eventos) | 805,7 MiB | 166 s | 332 |

  A execução pequena mostra o custo fixo (partida do Spark e do job, ≈ 96 s). Os 70 s a mais (140 DPU-s) processaram ≈ 0,78 GiB,
  ou seja, **≈ 20 GB por DPU-hora**. Essa é a vazão usada na extrapolação abaixo.
- **Duas execuções foram necessárias:** a primeira terminou em `FAILED` com a mensagem `SystemExit: 0`: o Glue trata qualquer
  `SystemExit` (mesmo com código 0) como falha. Corrigi o `etl_glue.py` para só levantar `SystemExit` com código diferente de zero.

### Custo de ponta a ponta para 1 TB em cada base (eventos, produtos, reviews e features)

Preços (região `us-east-1`):

| Item | Preço unitário | Fonte e data de consulta |
|---|---|---|
| Glue ETL (Spark) | US$ 0,44 por DPU-hora | [aws.amazon.com/glue/pricing](https://aws.amazon.com/glue/pricing/), consultado em 05/12/2026 (página sem região explícita) |
| Glue Crawler | US$ 0,44 por DPU-hora | mesma página e data |
| Glue Data Catalog | 1 M de objetos e 1 M de requisições grátis por mês | mesma página e data |
| Athena | US$ 5,00 por TB escaneado (mínimo de 10 MB por consulta) | [aws.amazon.com/athena/pricing](https://aws.amazon.com/athena/pricing/), consultado em 05/12/2026 (exemplos da página; região não explícita) |
| S3 Standard | US$ 0,023 por GB-mês | valor de lista público **não confirmado nesta consulta** (a tabela da página não foi extraída); conferir em calculator.aws antes de usar |

Premissas (a vazão e as proporções de armazenamento vêm das medições acima):

1. 4 bases de 1 TB (1 TB = 1.024 GB). `features` é derivada de `events` e não é lida pelo job; o job lê 3 bases em JSON = 3.072 GB.
2. **Vazão do Glue: 20 GB por DPU-hora**, medida no Lab (seção anterior). Extrapolação linear, o que subestima o custo se o *shuffle* da
   deduplicação crescer mais que linearmente com o volume.
3. Frequência: reprocessamento completo semanal (4 por mês).
4. Armazenamento, com as proporções medidas sobre o JSON de `raw` (805,7 MiB): `silver` = 140,7 MiB (17,5%) e `gold` = 214,6 MiB (26,6%, já com as duas
   organizações da fato). Para 3.072 GB de JSON: silver ≈ 536 GB, gold ≈ 818 GB, `raw` = 4.096 GB (4 bases). Total ≈ 5.451 GB.
5. Crawler: 4 execuções/mês, 2 DPU, 10 minutos cobrados por execução (no Lab ele levou ≈ 5,5 min). Catálogo: abaixo da faixa grátis.
6. Athena: 100 consultas/mês sobre a fato e 2.000 consultas pequenas nas tabelas gold (mínimo de 10 MB). Medido no Lab para a consulta de receita
   (5 M linhas, 624 MiB de eventos): **27.192.157 B** no layout plano e **2.594.534 B** no particionado. Para 1 TB de eventos (×1.681): ≈ 45,7 GB e ≈ 4,36 GB por consulta.

| Etapa | Conta | Custo mensal |
|---|---|---:|
| S3 (armazenamento) | 5.451 GB × US$ 0,023 | US$ 125,37 |
| Glue ETL | 3.072 GB ÷ 20 GB/DPU-h = 153,6 DPU-h × US$ 0,44 = US$ 67,58 por execução × 4 | US$ 270,34 |
| Glue Crawler | 4 × 2 DPU × (10/60 h) × US$ 0,44 | US$ 0,59 |
| Data Catalog | dentro da faixa grátis | US$ 0,00 |
| Athena, fato particionada | 100 × 4,36 GB ≈ 0,43 TB × US$ 5 | US$ 2,18 |
| Athena, tabelas gold | 2.000 × 10 MB ≈ 20 GB | US$ 0,10 |
| **Total** | | **≈ US$ 399 por mês** |

(Se a fato fosse consultada só no formato plano: 100 × 45,7 GB ≈ 4,6 TB, US$ 22,86 por mês, ou seja, ≈ 10 vezes mais caro que o particionado.)

**O que domina:** o Glue (≈ 68%) e o armazenamento (≈ 31%); Athena e catálogo são marginais *porque* a gold é pequena e a fato é particionada.
O preço do S3 (US$ 0,023/GB-mês) é valor de lista **não confirmado** na consulta de 05/12/2026 (a tabela da página não foi extraída): conferir em calculator.aws.

**O que mudaria para reduzir o custo:**
(1) processamento **incremental** (só dados novos por dia) em vez de reprocessar tudo toda semana, o que corta o Glue na proporção do volume novo;
(2) manter **uma só organização da fato** (a particionada), o que remove ≈ 409 GB de gold, e não gravar `features` (derivável);
(3) política de ciclo de vida do `raw` (arquivar ou mover para classe mais barata, verificando o preço atual); (4) compactar arquivos pequenos;
(5) classe de execução flexível do Glue para cargas sem urgência (verificar preço vigente).
**Workers para 1 TB por base:** com 153,6 DPU-h e meta de ≈ 2 h, usar ≈ 80 workers `G.1X` (80 ⇒ 1,92 h), mesmo custo em DPU-hora e menor tempo
(sujeito aos limites de DPU da conta).

## 3. Organização física dos dados (Athena)

Mesma tabela lógica (`fato_eventos`: `event_id`, `user_id`, `product_id`, `category`, `brand`, `event_type`, `price`, `event_ts`), gravada pelo job de duas formas:

| | `fato_eventos_plano` | `fato_eventos_particionado` |
|---|---|---|
| Layout | Parquet sem partição | Parquet particionado por `event_type` (`event_type=view/`, `add_to_cart/`, `purchase/`) |
| Consulta de teste | `SELECT category, ROUND(SUM(price),2) FROM <tabela> WHERE event_type='purchase' GROUP BY category` | idem |
| Bytes escaneados | **27.192.157** (≈ 25,9 MiB) | **2.594.534** (≈ 2,5 MiB) |
| Tempo de motor (ms) | **932** | **895** |
| Tempo total (ms) | **1.146** | **1.112** |

Medido em 06/12/2026 por `03_crawler_e_athena.sh` sobre 5.000.000 de eventos (prints em `evidencias/`). O particionado leu **10,5 vezes menos bytes**, e as
duas consultas retornaram a mesma receita por categoria (`casa` 25.766.547,13; `eletronicos` 25.745.953,17; `esporte` 25.076.682,32; `livros` 25.315.759,77; `moda` 25.674.345,26),
que coincide com a referência calculada de forma independente (`scripts/estatisticas_escala.py`).

**Por que a diferença ocorre:** no layout plano o Athena lê as colunas `event_type`, `price` e `category`
de todos os arquivos e só então filtra as linhas; no particionado, o filtro `event_type = 'purchase'` vira *partition pruning*: só o
diretório `event_type=purchase/` é listado e lido (≈ 10% das linhas, pois `purchase` pesa 1/10 nos dados), e a coluna de partição
nem é lida dos arquivos. Em ambos o formato colunar já poupa as colunas não usadas. Como o Athena cobra por byte escaneado, o menor
volume escaneado reduz custo e tempo. Neste volume (≈ 26 MiB escaneados) o tempo quase não mudou (≈ 0,9 s de motor nos dois): o custo fixo de planejar a consulta domina. A diferença de bytes é a que
se converte em custo, e ela cresce linearmente com o volume.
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

Prints 01 a 06 em `evidencias/` (ver `evidencias/LEIAME.md` para o comando de cada um).
