# Planejamento do projeto: plataforma de dados da MercadoFacil

> Documento escrito **antes** da implementação (primeiro commit de documentação).
> A seção "Revisão final" ao fim registra o que mudou em relação ao planejado.

## Problema de negócio

A MercadoFacil é um marketplace de e-commerce. Ela registra o comportamento dos
usuários (`view`, `add_to_cart`, `purchase`), mantém um catálogo de produtos e
recebe avaliações em texto. Hoje não há uma plataforma única que responda, de
forma repetível, perguntas como:

- Quais categorias geram mais receita e qual a participação de cada uma?
- Qual a taxa de conversão do funil (visualização → carrinho → compra)?
- O texto das avaliações concorda com a nota (`rating`) dada pelo cliente?
- É possível prever se um evento termina em compra?

O volume cresce (a amostra tem 60 eventos; o dataset em escala tem 5 milhões),
então a solução precisa funcionar na amostra e escalar na nuvem sem mudar a lógica.

## Objetivos (mensuráveis)

1. Entregar os 11 estágios (`wordcount`, `stream`, `nosql`, `rdd`, `sql`, `ml`,
   `nlp`, `dw`, `viz`, `pipeline`, `api`) executáveis por `./run.sh`, com código de
   saída 0 e saídas no formato do enunciado.
2. Reproduzir o ambiente em um `Dockerfile` (Python 3.10, JDK 17, bibliotecas
   fixadas em `requirements.txt`) e rodar tudo sem rede.
3. Processar o dataset em escala (5 milhões de eventos) na AWS Academy Learner Lab
   (`us-east-1`) com Glue 4.0, em três camadas (`raw`, `silver`, `gold`), com
   pelo menos 2 tabelas gold, e consultar a gold no Athena.
4. Manter `terraform fmt -check` e `terraform validate` sem erros e destruir a
   infraestrutura ao fim de cada sessão.
5. Documentar decisões com dados reais (tamanho, cardinalidade, tempo medido).

## Dados e fontes

Gerados de forma determinística por `gerar_dados.py` (seed 42):

| Coleção | Formato | Amostra | Escala (padrão) |
|---|---|---|---|
| `events` | JSONL / Parquet | 60 linhas | 5.000.000 linhas |
| `products` | JSON / Parquet | 10 linhas | 250.000 linhas |
| `reviews` | JSONL | 15 linhas | 1.250.000 linhas |
| `features` | Parquet | 60 linhas | 5.000.000 linhas |
| `titles.txt` | texto | 10 linhas | derivado de `products` |

Os números de escala vêm das fórmulas `_num_produtos` e `_num_reviews` do gerador.

## Ferramentas de Big Data (e por que cada uma)

| Tema | Ferramenta | Motivo (resumo; detalhes em `DECISOES.md`) |
|---|---|---|
| Hadoop/MapReduce | MapReduce explícito em Python (split, map, combine, shuffle, reduce) | `titles.txt` é minúsculo; o objetivo é o paradigma, sem custo de JVM |
| Streaming | Spark Structured Streaming com fonte de arquivos em micro-lotes | Mesmo motor do restante; Kafka exigiria broker, e a correção é offline |
| NoSQL | Modelo de documentos com agregação estilo MongoDB | O catálogo é um conjunto de produtos autocontidos, sem junções |
| RDD | Spark RDD (`reduceByKey`) | Exigência do estágio |
| SQL | Spark SQL sobre Parquet | Exigência do estágio; Parquet é colunar e tipado |
| ML | scikit-learn | 5 milhões de linhas e 3 features cabem em memória; configuração exigida |
| NLP | Léxico em Python puro | Regra determinística definida pelo enunciado |
| DW / Viz | Python puro + matplotlib | Entradas já agregadas (poucas linhas) |
| API | `http.server` com `ThreadingHTTPServer` | Sem dependências extras, processo próprio, concorrente |
| Nuvem | S3 + Glue (PySpark) + Glue Catalog + Athena, via Terraform | Serviços liberados no Learner Lab, paga-se só pelo tempo de execução |

## Arquitetura

O desenho está em `docs/img/arquitetura.png` (fonte em `docs/img/arquitetura.mmd`).
Camadas: origem (gerador) → ingestão (`raw`) → limpeza e validação (`silver`) →
tabelas de negócio (`gold`) → consumo (Athena, estágios locais, API e gráficos).
A versão final e as mudanças estão na seção "Revisão final" abaixo.

## Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| SCP do Learner Lab bloqueia `aws_s3_bucket` | Infra não sobe | Criar o bucket por `null_resource` com AWS CLI e destruir no `destroy` |
| Sessão do Lab expira (~4 h) | Perda de evidências | Rodar primeiro com volume pequeno e fazer `destroy` ao fim de cada sessão |
| Resultado diferente do esperado por ponto flutuante | Perda de nota na regra de negócio | Somar em centavos inteiros (RDD) e formatar com `f"{x:.2f}"` |
| Spark não inicia sem rede no container | Estágios não executam | Fixar `127.0.0.1` como host/driver e UI desligada |
| Uso de IA mal documentado | Tratado como omissão | `docs/USO_DE_IA.md` e registros em `docs/ia/` |
| Custo na AWS fora do Lab | Gasto real | Usar só o Learner Lab; custo de 1 TB é estimativa teórica |

## Cronograma

| Etapa | Entrega |
|---|---|
| 1 | Planejamento, fundamentos e ambiente (`Dockerfile`, `run.sh`) |
| 2 | Estágios Python puro: `wordcount`, `nosql`, `nlp`, `dw`, `viz`, `ml` |
| 3 | Estágios Spark: `stream`, `rdd`, `sql`, `pipeline` e `api` |
| 4 | Testes automatizados e documentos (`modelo-dimensional`, `visualizacao`, `analise`, `api`) |
| 5 | Terraform e job Glue (execução local primeiro) |
| 6 | Execução no Learner Lab (volume pequeno, depois completo), evidências e `destroy` |
| 7 | Revisão do desenho, `USO_DE_IA.md` e entrega por PR |

## Revisão final (o que mudou em relação ao planejado)

- **Desenho de arquitetura:** `docs/img/arquitetura.png` (fonte editável em `arquitetura.mmd`, Mermaid) mostra local (container) e nuvem. Em relação ao
  desenho inicial foram incluídos a `quarentena/` (rejeitados com motivo), o estágio `api` e as duas organizações físicas da tabela fato para a comparação no Athena.
- **Streaming:** planejado com Kafka como alternativa; ficou Spark Structured Streaming com fonte de arquivos, porque a correção roda sem rede nem broker.
- **Validação:** o SQL do modelo dimensional é testado em SQLite (`tests/test_modelo.py`), e a referência de resultados em escala vem de `scripts/estatisticas_escala.py`.
- **Pendências que dependem da execução no Learner Lab:** medições do Glue, bytes escaneados no Athena e evidências 1 a 6 (ver `aws-lab/nuvem.md`).
