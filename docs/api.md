# API de consulta

Serviço HTTP local, somente leitura, que serve as saídas dos estágios anteriores.

## Como subir

```bash
./run.sh api --input <diretório> [--port 8000]
```

O diretório precisa conter `revenue_by_category.csv`, `top_categories.csv`,
`dashboard_dataset.csv` e `pipeline_summary.json` (nomes exatos). Os arquivos são lidos uma vez na
inicialização. Se faltar algum, o processo termina com código 1. O serviço escuta em `0.0.0.0`,
roda em primeiro plano e encerra com `SIGTERM` ou `SIGINT` (código 0). Não requer rede nem AWS.

Exemplo completo com a amostra:

```bash
./run.sh sql      --input data/amostra --output saida/revenue_by_category.csv
./run.sh dw       --input saida/revenue_by_category.csv --output saida/top_categories.csv
./run.sh viz      --input saida/top_categories.csv      --output saida/dashboard_dataset.csv
./run.sh pipeline --input data/amostra                  --output saida/pipeline_summary.json
./run.sh api --input saida --port 8000
```

## Contrato

Todas as respostas são JSON UTF-8 (`Content-Type: application/json; charset=utf-8`) com chaves ordenadas.

| Método e caminho | Resposta |
|---|---|
| `GET /health` | `200` `{"status": "ok"}` |
| `GET /receita-por-categoria` | `200`, lista de `{"category", "revenue"}` ordenada por `category`; `revenue` é texto com 2 casas |
| `GET /receita-por-categoria/{categoria}` | `200` com um objeto; `404` `{"erro": "..."}` se a categoria não existir |
| `GET /top-categorias` | `200`, conteúdo de `dashboard_dataset.csv`, ordenado por `rank` (inteiro); `revenue` e `pct_share` são texto com 2 casas |
| `GET /resumo` | `200`, conteúdo de `pipeline_summary.json` |

Erros (sempre `{"erro": "<mensagem>"}`):

- caminho inexistente: `404`;
- método diferente de `GET` em caminho existente: `405` com cabeçalho `Allow: GET`.

## Exemplos (valores da amostra)

```text
$ curl -s localhost:8000/health
{"status": "ok"}

$ curl -s localhost:8000/receita-por-categoria
[{"category": "eletronicos", "revenue": "679.58"}, {"category": "livros", "revenue": "885.52"}, {"category": "moda", "revenue": "251.16"}]

$ curl -s localhost:8000/receita-por-categoria/livros
{"category": "livros", "revenue": "885.52"}

$ curl -s -w ' %{http_code}\n' localhost:8000/receita-por-categoria/casa
{"erro": "categoria não encontrada: casa"} 404

$ curl -s localhost:8000/top-categorias
[{"category": "livros", "pct_share": "48.76", "rank": 1, "revenue": "885.52"}, ...]

$ curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8000/health
405
```

## Testes

`python -m pytest tests/test_api.py` sobe o servidor numa porta livre e verifica os endpoints,
os erros 404/405, a ordenação, a falha de inicialização sem arquivos e 200 requisições
concorrentes com 32 clientes.
