# Decisões técnicas

Fatos dos dados usados nas justificativas (medidos com `scripts/estatisticas_escala.py`, ver `fundamentos.md`):
amostra = 60 eventos / 10 produtos / 15 reviews; escala = 5.000.000 eventos (654 MB de JSONL), 250.000 produtos,
1.250.000 reviews; vocabulário fechado de títulos (5 adjetivos × 8 substantivos × 5 marcas = 18 palavras distintas);
50 usuários; 5 categorias; `event_type` na proporção 6:3:1 (view, add_to_cart, purchase).

## Ambiente (Docker)
- **Problema:** garantir que a correção, sem rede, rode com Python 3.10, JDK 17 e as bibliotecas fixadas.
- **Escolha:** `python:3.10-slim-bookworm` + `openjdk-17-jre-headless` + `procps`, e `pip install -r requirements.txt`; `JAVA_HOME` por link estável (`/usr/lib/jvm/java-17`) para funcionar em amd64 e arm64.
- **Alternativas consideradas:** imagem oficial do Spark (traria Spark/Python próprios e versões diferentes do `requirements.txt`); JDK completo.
- **Por que a escolha:** o `pyspark==3.5.1` do pip já traz o Spark, e só falta a JVM; a imagem slim reduz o tempo de build. O JRE basta para executar o Spark. `procps` porque os scripts do Spark chamam `ps`.
- **Limitações e riscos:** o build exige rede (apt e pip). A tag `python:3.10-slim` passou a apontar para o Debian *trixie*, que não tem o pacote `openjdk-17-jre-headless` (o `docker build` falhou com "has no installation candidate"); por isso a base foi fixada em `-bookworm`. Imagem construída e 23 testes passando dentro dela.
- **O que mudaria:** com várias provas de Spark, uma imagem base própria com as dependências já instaladas.

## wordcount
- **Problema:** contar palavras de `titles.txt` (10 linhas na amostra; 250.000 em escala) seguindo o paradigma do Hadoop.
- **Escolha:** MapReduce com as fases explícitas em Python: *input splits*, `map` (palavra, 1), *combiner* local, *shuffle* com particionador por CRC32 e `reduce`, e ordenação final por (-count, word).
- **Alternativas consideradas:** `RDD.flatMap/reduceByKey` no Spark; Hadoop Streaming real.
- **Por que a escolha:** o texto é minúsculo e de vocabulário fechado (14 palavras distintas na amostra, no máximo 18 em escala), então o combiner reduz o shuffle a, no máximo, 18 pares por split, e dá para mostrar cada etapa sem custo de JVM. O particionador usa CRC32 porque o `hash()` do Python muda a cada processo (quebraria o determinismo).
- **Limitações e riscos:** roda em um processo (não distribui de fato); lê o arquivo inteiro em memória (≈ poucos MB em escala, mas não serviria para TB).
- **O que mudaria:** com títulos de ordem de GB, trocaria por Spark/Hadoop Streaming lendo de HDFS/S3 com os mesmos passos.

## stream
- **Problema:** consumir `events.jsonl` como fluxo e entregar a contagem acumulada por `event_type`.
- **Escolha:** Spark Structured Streaming com fonte de arquivos: o arquivo vira micro-lotes de 10 linhas numa pasta temporária, lidos um por gatilho (`maxFilesPerTrigger=1`, `availableNow`), agregação `groupBy().count()` em modo `complete` e sink de memória.
- **Alternativas consideradas:** Kafka + Spark (consumidor de tópico); `Dstream`/Spark Streaming clássico.
- **Por que a escolha:** a correção roda sem rede e sem broker; a fonte de arquivos dá o mesmo modelo de micro-lotes e estado acumulado do Kafka. O modo `complete` é adequado porque o resultado tem só 3 chaves (`event_type`). `availableNow` encerra sozinho depois de consumir tudo.
- **Limitações e riscos:** não prova leitura de tópico real; micro-lotes de 10 linhas deixam a amostra lenta (6 lotes) em relação ao volume; o estado `complete` não serve para chaves de alta cardinalidade.
- **O que mudaria:** com eventos reais chegando, trocaria a fonte por Kafka (`readStream.format("kafka")`) e usaria *checkpoint* durável e janelas de tempo.

## NoSQL
- **Problema:** consultar o catálogo (10 produtos na amostra; 250.000 em escala) agrupando por categoria.
- **Escolha:** modelo de **documentos** (um documento por produto, autocontido), com índice secundário em `category` e consulta por pipeline de agregação (`$group` + `$sum`) sobre uma coleção em memória; *parser* e *printer* com round-trip testado.
- **Alternativas consideradas:** chave-valor (produto por `product_id`); colunar largo; grafo.
- **Por que a escolha:** o catálogo é de entidades independentes, com 5 atributos e sem junções; o acesso típico é por produto ou por categoria (5 valores), natural em documentos. Chave-valor não permite agregar por categoria sem varrer tudo.
- **Limitações e riscos:** a coleção é implementada em memória, só suporta `$group/$sum` e não persiste; em escala (35 MB de JSON) cabe em memória, mas não escalaria para catálogos muito maiores.
- **O que mudaria:** um MongoDB/DynamoDB real com índice em `category` se o catálogo crescesse ou precisasse de escritas concorrentes.

## RDD
- **Problema:** somar a receita das compras por usuário (6 usuários com compra na amostra; 50 em escala).
- **Escolha:** `textFile` → `filter` → `map` para `(user_id, centavos)` → `reduceByKey` → `sortByKey` → `collect`; valores somados como **centavos inteiros** e formatados com `Decimal`.
- **Alternativas consideradas:** `groupByKey`; DataFrame com `groupBy().sum()` (proibido no estágio).
- **Por que a escolha:** `reduceByKey` combina por partição antes do *shuffle* (só 50 chaves em escala), enquanto `groupByKey` enviaria todos os preços. A soma em centavos é exata e independe da ordem de agregação entre partições, evitando diferença de ponto flutuante no 2º decimal.
- **Limitações e riscos:** o RDD de linhas JSON faz o parse de cada linha duas vezes (filtro e map); `collect` traz o resultado inteiro ao driver (50 linhas).
- **O que mudaria:** com milhões de chaves, escreveria o resultado de forma distribuída em vez de `collect`, e faria o parse uma só vez.

## SQL
- **Problema:** somar a receita das compras por categoria juntando `events` e `products`.
- **Escolha:** Spark SQL sobre os Parquet, com *views* temporárias e uma consulta `JOIN` + `WHERE event_type='purchase'` + `GROUP BY category`.
- **Alternativas consideradas:** DataFrame API (`join().groupBy().agg()`); pandas.
- **Por que a escolha:** o enunciado exige SQL na API estruturada; o Catalyst empurra o filtro de `purchase` e lê só `event_type`, `price` e `product_id` do Parquet colunar. A junção é de 5 M linhas com 250 mil produtos em escala, e o otimizador pode usar *broadcast* da tabela menor.
- **Limitações e riscos:** `SUM` de `double` pode diferir nos centavos em dados enormes (mitigado por `ROUND(...,2)` e porque os valores têm 2 casas); categorias sem compra não aparecem.
- **O que mudaria:** para valores monetários em produção, usaria `DECIMAL(12,2)` em vez de `double`.

## ML
- **Problema:** prever `converteu` a partir de `price`, `price_ratio` e `user_bucket`.
- **Escolha:** `DecisionTreeClassifier(random_state=42)` e `train_test_split(test_size=0.3, random_state=42)`, conforme exigido; saída `{"accuracy": ...}` arredondada a 4 casas.
- **Alternativas consideradas:** regressão logística; MLlib do Spark; modelo de maioria como linha de base.
- **Por que a escolha:** a configuração é imposta, e o dado (3 features numéricas, 5 M linhas) cabe em memória, sem precisar de MLlib. Medi em escala 0,8112 contra 0,9000 do classificador de maioria: o modelo é pior que a linha de base (ver `analise.md`).
- **Limitações e riscos:** sobreajuste (profundidade 143 e ≈ 645 mil folhas em escala); as features são independentes do rótulo no gerador; a acurácia engana com 10% de positivos. `event_type_idx` não é usada por vazamento de alvo.
- **O que mudaria:** com sinal real, limitaria a profundidade, usaria F1/AUC-PR e validação cruzada.

## NLP
- **Problema:** contar tokens e classificar o sentimento de cada review com o léxico dado.
- **Escolha:** Python puro: `str.split()` e conjuntos (`frozenset`) de positivos e negativos, comparando as contagens.
- **Alternativas consideradas:** `pyspark.ml` (Tokenizer); classificador supervisionado usando o `rating`.
- **Por que a escolha:** a regra é determinística e definida no enunciado; a amostra tem 15 linhas, e em escala 1,25 M de frases curtas (≈ 6 tokens), de custo linear e trivial. Busca em `frozenset` é O(1) por token.
- **Limitações e riscos:** não trata negação ("nao recomendo" dá empate = `neu`), flexões ou sinônimos.
- **O que mudaria:** com texto livre real, modelo supervisionado ou de linguagem; com muito volume, a mesma regra em UDF/`explode` no Spark.

## DW
- **Problema:** ranquear as 5 maiores categorias por receita.
- **Escolha:** leitura do CSV, `Decimal` para comparar receitas, ordenação por (-receita, categoria) e `rank` sequencial.
- **Alternativas consideradas:** Spark `Window.rank()`; `pandas.nlargest`.
- **Por que a escolha:** a entrada já é agregada (5 linhas em escala), então um mecanismo distribuído só traria custo. `Decimal` evita erro de ponto flutuante em empates de receita.
- **Limitações e riscos:** o `rank` sequencial não repete posição em empate (desempata por nome, como o enunciado manda).
- **O que mudaria:** com milhares de categorias, um `Window` no Spark ou SQL no armazém.

## visualização
- **Problema:** gerar o dataset do painel com a participação percentual e dois gráficos.
- **Escolha:** `pct_share = revenue / soma × 100` em ponto flutuante, formatado a 2 casas; gráficos de barras com matplotlib.
- **Alternativas consideradas:** pizza; BI como Superset/QuickSight.
- **Por que a escolha:** poucas categorias nominais (3 na amostra, 5 em escala) com valores próximos em escala (25,08 M a 25,77 M); barras permitem comparar comprimentos, o que a pizza não faz bem. O CSV é o contrato do painel.
- **Limitações e riscos:** as participações arredondadas podem somar 100,01 (na amostra: 48,76 + 37,42 + 13,83); matplotlib gera imagem estática, sem interatividade.
- **O que mudaria:** um painel interativo (QuickSight/Superset) lendo as tabelas gold do Athena.

## pipeline integrado
- **Problema:** consolidar os estágios num único resumo JSON.
- **Escolha:** executar os estágios em ordem, reutilizando as funções (uma única `SparkSession`), com arquivos intermediários num diretório temporário, e montar o resumo.
- **Alternativas consideradas:** orquestrador (Airflow/Step Functions); chamar `run.sh` como subprocesso.
- **Por que a escolha:** são 7 etapas encadeadas em minutos; uma sessão Spark compartilhada evita pagar a partida da JVM várias vezes. Chamar funções evita `subprocess` e testa o mesmo código dos estágios.
- **Limitações e riscos:** sem retomada em caso de falha no meio; não paraleliza etapas independentes.
- **O que mudaria:** com periodicidade e dependências reais, um orquestrador com reexecução de etapas.

## api
- **Problema:** servir 5 endpoints somente leitura, concorrentes, em processo próprio.
- **Escolha:** `http.server.ThreadingHTTPServer` da biblioteca padrão, dados carregados uma vez na inicialização e respostas JSON com chaves ordenadas; HTTP/1.1 com `Content-Length`.
- **Alternativas consideradas:** FastAPI + uvicorn; Flask + gunicorn.
- **Por que a escolha:** os dados são 4 arquivos pequenos em memória e só há 5 rotas `GET`; uma thread por conexão atende bem a concorrência. Não adiciona dependências fora do `requirements.txt` fixado, e a API sobe em menos de 1 s (limite: 30 s).
- **Limitações e riscos:** sem TLS, autenticação ou limite de taxa; uma thread por conexão não escala a milhares de clientes simultâneos; não recarrega os arquivos.
- **O que mudaria:** com tráfego real, FastAPI/uvicorn atrás de um proxy reverso, com autenticação e cache.

## Nuvem (AWS)

### Alternativa ao recurso bloqueado para criar o bucket
- **Problema:** `aws_s3_bucket` é bloqueado por SCP, mas o bucket precisa nascer e sumir com a infra.
- **Escolha:** `null_resource` com `local-exec` chamando a AWS CLI (`create-bucket`, bloqueio de acesso público) e, no `destroy`, `aws s3 rb --force`.
- **Alternativas consideradas:** `aws_s3_directory_bucket` (S3 Express One Zone, exige zona de disponibilidade e outro modelo de acesso); bucket criado à mão e importado.
- **Por que a escolha:** mantém o ciclo de vida (criar e destruir) dentro do `terraform apply/destroy`, e o `--force` esvazia o bucket antes de remover, como exigido. O nome é variável por aluno.
- **Limitações e riscos:** exige a AWS CLI e credenciais no ambiente do Terraform; o bucket não é gerenciado como recurso (drift não é detectado); se o `apply` falhar no meio, o `destroy` pode precisar de limpeza manual.
- **O que mudaria:** fora do Lab, o recurso `aws_s3_bucket` com versionamento e criptografia.

### Definição e propósito de cada camada (`raw`, `silver`, `gold`)
- **Problema:** separar dado bruto, dado confiável e dado de negócio para reprocessar e auditar.
- **Escolha:** `raw/` = os arquivos como foram gerados, imutáveis; `silver/` = Parquet tipado, sem duplicata nem inválidos; `gold/` = tabelas de negócio (`receita_por_categoria`, `funil_por_categoria`) e a fato nas duas organizações físicas; `quarentena/` = rejeitados com motivo.
- **Alternativas consideradas:** duas camadas (raw e curated); ETL direto raw para gold.
- **Por que a escolha:** o JSON (654 MB só de eventos) é lento e sem tipos; o Parquet tipado e validado na silver serve a várias tabelas gold sem reler e revalidar o JSON. Manter `raw` intocada permite refazer a silver se uma regra mudar.
- **Limitações e riscos:** duplica o dado em 3 camadas (custo de S3, ver `nuvem.md`); a silver sozinha não resolve a qualidade semântica.
- **O que mudaria:** com volume muito maior e atualização diária, processamento incremental por partição de data.

### Regras de validação da silver e tratamento dos rejeitados
- **Problema:** impedir que dado inválido distorça a receita sem perder o registro.
- **Escolha:** regras de tipo, nulos, domínio de `event_type`, preço maior que zero, deduplicação por `event_id` e integridade com produtos (lista completa em `REGRAS_SILVER.md`); rejeitados vão para `quarentena/` com `motivo` e o JSON bruto.
- **Alternativas consideradas:** descartar silenciosamente; corrigir/imputar valores (ex.: preço pelo catálogo).
- **Por que a escolha:** os dados têm preço de evento variando ±10% do catálogo; imputar esconderia o problema, e descartar apagaria a evidência. Ler tudo como texto dá motivo preciso por campo, em vez de `null`.
- **Limitações e riscos:** a deduplicação usa janela por `event_id` (um *shuffle* de 5 M chaves); o primeiro motivo mascara os seguintes; as regras de preço não detectam valores absurdos, mas positivos.
- **O que mudaria:** limites estatísticos de preço (ex.: fora de 3 desvios do catálogo) se houver outliers reais.

### Escolha das tabelas gold
- **Problema:** responder às perguntas de negócio e comparar layouts no Athena.
- **Escolha:** `receita_por_categoria` (mesma regra do estágio `sql`), `funil_por_categoria` (views, carrinho, compras, taxa de conversão) e `fato_eventos_*` (nível de evento enriquecido com categoria e marca).
- **Alternativas consideradas:** só a tabela de receita; um cubo por dia e categoria.
- **Por que a escolha:** receita e funil são agregações pequenas (5 linhas em escala) que atendem painéis a custo mínimo no Athena; a fato é grande (5 M linhas) e é o único lugar em que o layout físico faz diferença mensurável.
- **Limitações e riscos:** as duas cópias da fato dobram o armazenamento da gold; não há dimensão de tempo agregada.
- **O que mudaria:** na produção, só a fato particionada, e tabelas agregadas por dia.

### Tipo e número de workers do job
- **Problema:** dimensionar o Glue para 5 M eventos (≈ 840 MB de JSON) no Learner Lab.
- **Escolha:** Glue 4.0, `G.1X`, 2 workers (mínimo para o tipo).
- **Alternativas consideradas:** `G.2X` ou 10 workers; Glue Python Shell.
- **Por que a escolha:** o dado cabe com folga em um executor de 16 GB; mais DPUs elevam o custo sem encurtar a execução, que é dominada pela partida do job. O Python Shell não executa Spark.
- **Medido no Lab:** 5 M eventos (805,7 MiB de JSON) em 166 s e 332 DPU-segundos com 2 workers `G.1X` (50 mil eventos: 96 s e 192 DPU-s), ≈ 20 GB por DPU-hora; a execução é dominada pela partida do job.
- **Limitações e riscos:** a deduplicação por janela sobre 5 M chaves pode gerar *spill* em disco em 1 executor (não observado nesta execução); a extrapolação para 1 TB assume escala linear.
- **O que mudaria:** com 1 TB por base, ≈ 50 workers `G.1X` (cálculo em `nuvem.md`).

### Organização física dos dados comparada no Athena
- **Problema:** mostrar como o layout muda o volume escaneado e o custo.
- **Escolha:** a mesma tabela `fato_eventos` em Parquet plano e em Parquet particionado por `event_type`.
- **Alternativas consideradas:** CSV contra Parquet; partição por data.
- **Por que a escolha:** a consulta de receita filtra `event_type = 'purchase'`, ≈ 10% das linhas (500.338 de 5.000.000), então a poda de partição deve reduzir muito os bytes lidos; a coluna tem só 3 valores (poucas partições, sem explosão de arquivos pequenos).
- **Medido no Lab (5 M linhas):** plano 27.192.157 B escaneados, particionado 2.594.534 B (10,5× menos); tempo de motor 932 ms contra 895 ms. A economia aparece nos bytes (custo), e não no tempo, neste volume.
- **Limitações e riscos:** a partição por coluna de baixa cardinalidade só ajuda consultas que filtram por ela.
- **O que mudaria:** com consultas por período, partição por data (`event_date`), e compactação para evitar arquivos pequenos.
