# Fundamentos de Big Data na MercadoFacil

Todos os números abaixo vêm do gerador oficial (`gerar_dados.py`, seed 42), medidos
com `scripts/estatisticas_escala.py`, que repete a mesma sequência de sorteios do
gerador sem guardar o dataset. A validação foi feita contra a amostra: com
`--volume 60` o script reproduz byte a byte os tamanhos de `data/amostra/*.json*`
(7.730 B, 1.416 B e 1.772 B) e a mesma receita por categoria.

## 1. Características de Big Data

| Característica | Evidência nos dados da MercadoFacil |
|---|---|
| **Volume** | Em escala: 5.000.000 eventos (`events.jsonl` = **653.947.457 B ≈ 624 MiB**), 250.000 produtos (`products.json` = 35.255.819 B ≈ 33,6 MiB) e 1.250.000 reviews (`reviews.jsonl` = 150.439.717 B ≈ 143,5 MiB). Total JSON ≈ 840 MB. O volume cresce linearmente com `--volume` (cerca de 131 B por evento). O cenário de custo do enunciado (1 TB por base) é ~1.700 vezes maior que o `events.jsonl` atual. |
| **Velocidade** | Eventos de clique/carrinho/compra chegam continuamente e justificam processamento em fluxo (estágio `stream`). No dataset sintético, o gerador espaça 1 evento a cada 60 s (`TS_STEP`), então 5 M eventos cobrem ≈ 9,5 anos de linha do tempo. Esse número é artefato do gerador, não de uma taxa real; a taxa real de produção da MercadoFacil não consta nos dados. |
| **Variedade** | 4 formatos de entrada: JSON Lines (eventos, reviews), array JSON (catálogo), texto livre (reviews, títulos) e Parquet (`features`). Há dados estruturados (preço, ids) e não estruturados (`text` das reviews, 9 frases distintas na amostra). |
| **Veracidade** | O preço do evento varia de −10% a +10% em relação ao catálogo (`uniform(0.9, 1.1)`); no dataset em escala os preços de evento vão de 9,03 a 549,89, contra uma faixa de catálogo de 10 a 500. Logo há divergência entre duas fontes do mesmo atributo e é preciso validar (silver). Também existe risco de duplicatas de `event_id` em ingestão real. |
| **Valor** | Funil em escala: 3.002.011 views, 1.497.651 adds ao carrinho e 500.338 compras (≈ 16,7% das views viram compra; 10,0% dos eventos são compra). A receita total de compras é R$ 127.579.287,65, distribuída quase uniformemente entre as 5 categorias (de R$ 25,08 M a R$ 25,77 M). Esse é o dado que sustenta decisões de preço e campanhas. |

Observação crítica: a cardinalidade de usuários é fixa (50, `USER_SPAN`) e todos compram,
então o dataset sintético não reproduz a cauda longa de um marketplace real. Isso afeta a
variedade e o valor reais, mas não a infraestrutura de volume necessária.

## 2. Estratégia de escalabilidade

**Escolha: escalar horizontalmente com processamento distribuído (Spark em Glue) sobre armazenamento
desacoplado em objetos (S3) em formato colunar (Parquet).**

- *Por quê:* o `events.jsonl` de 624 MiB ainda cabe em uma máquina, mas o cenário de 1 TB por base
  não cabe (o limite de RAM de um worker G.1X é 16 GB). Computação e armazenamento separados
  permitem aumentar workers só durante o job e pagar só pelo tempo de uso.
- *Parquet:* as consultas de negócio leem poucas colunas (`event_type`, `price`, `product_id`); o
  formato colunar evita ler o resto, e o particionamento por `event_type` reduz ainda mais o volume
  escaneado (ver `aws-lab/nuvem.md`).
- *Trade-offs:* (a) escalar verticalmente (máquina maior) é mais simples e sem *shuffle* distribuído, mas
  tem teto e ponto único de falha; (b) o Spark distribuído tem custo de partida (minutos por execução
  no Glue) e de *shuffle*, ruim para volumes pequenos, por isso a amostra roda em `local[2]`;
  (c) desacoplar armazenamento costuma trazer latência maior que HDFS com localidade de dados.
- *Quando mudar:* se a latência exigida cair para segundos, a camada de serving deve sair de Athena
  para um armazém de baixa latência.

## 3. Riscos éticos e de privacidade

| Dado | Por que exige cuidado | Medida |
|---|---|---|
| `user_id` + `event_type` + `ts` | Histórico de navegação e compra é dado pessoal quando associado a uma pessoa identificável (LGPD, Lei 13.709/2018, art. 5º, I). Combinado com outros dados pode reidentificar. | Pseudonimizar o identificador (hash com sal guardado fora do dataset), minimizar campos, definir base legal e prazo de retenção. |
| `text` das reviews | Texto livre pode conter nome, telefone, endereço ou dados de saúde. | Detectar e mascarar PII antes da camada silver; restringir acesso à `raw`. |
| Perfil de consumo e modelo `converteu` | Decisões automatizadas sobre o titular (art. 20 da LGPD): direito de revisão. Risco de viés e de discriminação por preço. | Documentar o modelo, auditar vieses e não usar atributos sensíveis. |
| Acesso e logs | Vazamento por permissões amplas. | Princípio do menor privilégio (IAM), bucket privado com bloqueio de acesso público, criptografia em repouso, trilha de auditoria. |

Dados sensíveis (art. 5º, II) não aparecem no schema atual. Os dados deste trabalho são sintéticos, mas o desenho
trata o domínio como real. Os direitos do titular (acesso, correção, eliminação) exigem que o
`user_id` seja localizável nas camadas `raw`, `silver` e `gold`, o que favorece manter uma chave
rastreável de pseudônimos.

## HDFS: blocos e espaço bruto do `events.jsonl` em escala

Tamanho medido: **653.947.457 B**. Bloco: 128 MB = 128 × 1024² = 134.217.728 B. Fator de replicação: 3.

- Blocos lógicos: ⌈653.947.457 / 134.217.728⌉ = ⌈4,872⌉ = **5 blocos** (4 cheios de 128 MiB e 1 final de
  653.947.457 − 4 × 134.217.728 = 117.076.545 B ≈ 111,7 MiB).
- Réplicas armazenadas: 5 × 3 = **15 blocos físicos**.
- Espaço bruto: 653.947.457 × 3 = **1.961.842.371 B ≈ 1,83 GiB**. O HDFS não reserva o bloco inteiro: o último ocupa só os bytes reais.
- Metadados: 5 entradas de bloco no NameNode, cada uma com 3 localizações.

O que cada parâmetro garante:

- **Bloco de 128 MB**: grande para amortizar *seeks* e reduzir metadados no NameNode, e unidade de
  paralelismo (5 tarefas map, uma por bloco).
- **Replicação 3**: tolerância a falha de até 2 DataNodes por bloco, com leituras locais em
  mais nós. O custo é 3× de disco.
