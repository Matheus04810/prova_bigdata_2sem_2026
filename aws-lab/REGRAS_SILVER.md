# Regras da camada silver

Implementadas em `aws-lab/job/etl_glue.py`. A leitura da `raw` é feita com todos os campos como
texto, e a tipagem é validada depois. Assim um valor inválido é rejeitado com motivo preciso em vez de
virar `null` silencioso. Cada registro rejeitado vai para `quarentena/origem=<events|products|reviews>/` com as colunas
`motivo` e `registro` (o JSON bruto original). O motivo gravado é o **primeiro** que se aplica, na ordem das tabelas abaixo.

## events

| Ordem | Regra | Motivo na quarentena |
|---|---|---|
| 1 | Linha que não é JSON válido (truncada, corrompida) | `registro_corrompido` |
| 2 | `event_id` nulo ou vazio | `event_id_nulo` |
| 3 | `user_id` nulo / não inteiro | `user_id_nulo` / `user_id_tipo_invalido` |
| 4 | `product_id` nulo / não inteiro | `product_id_nulo` / `product_id_tipo_invalido` |
| 5 | `ts` nulo / não inteiro | `ts_nulo` / `ts_tipo_invalido` |
| 6 | `event_type` nulo ou fora de `view`, `add_to_cart`, `purchase` | `event_type_fora_do_dominio` |
| 7 | `price` nulo / não numérico (ou NaN) | `price_nulo` / `price_tipo_invalido` |
| 8 | `price` menor ou igual a 0 | `price_invalido` |
| 9 | `event_id` repetido: fica o de menor `ts` (desempate determinístico por `user_id`, `product_id`, `event_type`, `price`) | `duplicata_event_id` |
| 10 | `product_id` que não existe na silver de produtos (integridade referencial) | `produto_inexistente` |

Saída: `silver/events/` em Parquet com `event_id` string, `user_id`, `product_id`, `ts` long,
`event_type` string, `price` double (2 casas) e `event_ts` timestamp (UTC).

## products

`registro_corrompido`; `product_id_nulo` / `product_id_tipo_invalido`; `category_nula`; `brand_nula`; `title_nulo`;
`price_nulo` / `price_tipo_invalido`; `price_invalido` (menor ou igual a 0); `duplicata_product_id` (fica o de menor `title`, determinístico).

## reviews

`registro_corrompido`; `review_id_nulo`; `product_id_nulo` / `product_id_tipo_invalido`; `rating_nulo` /
`rating_tipo_invalido`; `rating_fora_da_faixa` (fora de 1 a 5); `text_nulo`; `duplicata_review_id`; `produto_inexistente`.

## Por que assim

- Rejeitar com motivo, e não apagar, mantém auditoria e permite reprocessar depois de corrigir a origem.
- Preço menor ou igual a zero é rejeitado porque a receita é soma de `price`; um valor negativo mascararia compras.
- `category`/`brand` não têm domínio fechado na regra, pois novas categorias são legítimas no negócio; só não podem ser vazias.
- A deduplicação por `event_id` usa janela com ordenação total, para o resultado não depender de ordem de partições.

## Como testar

`./aws-lab/scripts/rodar_job_local.sh` roda o job num volume pequeno, primeiro com dados limpos (quarentena
vazia) e depois com 14 defeitos injetados por `sujar_dados.py` (quarentena deve bater com `esperado.json`).
`conferir_local.py` também compara silver e gold com uma referência em Python puro.
