# Visualização

Gráficos gerados por `scripts/gerar_graficos.py` a partir das saídas dos estágios sobre a
amostra (`dashboard_dataset.csv` do estágio `viz` e `event_counts.csv` do estágio `stream`).

## 1. Qual categoria concentra a receita?

![Receita por categoria](img/receita_por_categoria.png)

- **Pergunta:** quais categorias geram mais receita e que fração do total cada uma representa?
- **Leitura:** na amostra, `livros` lidera com R$ 885,52 (48,76%), seguida de `eletronicos` (37,42%) e `moda` (13,83%).
  Com apenas 6 compras, a amostra serve para validar o pipeline, não para concluir sobre o negócio.
  Em escala as 5 categorias ficam entre R$ 25,08 M e R$ 25,77 M (`analise.md`).
- **Tipo de gráfico:** barras horizontais ordenadas por `rank`. A comparação é de uma medida entre categorias nominais, e o comprimento das barras é a
  codificação mais precisa de se ler; os nomes de categoria ficam legíveis no eixo e o rótulo traz valor e percentual, dispensando legenda.
  Pizza foi descartada: com fatias parecidas é difícil comparar ângulos.

## 2. Onde o funil perde clientes?

![Funil de conversão](img/funil_conversao.png)

- **Pergunta:** quantos eventos chegam a cada etapa (visualização, carrinho, compra)?
- **Leitura:** das 40 views da amostra, 14 viram carrinho e 6 viram compra (15% das views). Em escala a proporção é de 16,7%
  de compras sobre as views, e a maior perda está entre a visualização e o carrinho.
- **Tipo de gráfico:** barras verticais na ordem do funil, com rótulo de percentual relativo às views. A sequência de etapas é categórica e ordenada, e o
  ponto de interesse é a queda entre barras consecutivas. As cores alternadas só separam as etapas, e o valor aparece em texto, então a leitura não depende da cor.

## Como regenerar

```bash
python scripts/gerar_graficos.py --dados <dir com dashboard_dataset.csv e event_counts.csv> --saida docs/img
```
