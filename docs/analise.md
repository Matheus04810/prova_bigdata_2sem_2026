# Análise dos resultados

## Resultados na amostra (seed 42, 60 eventos)

| Item | Resultado |
|---|---|
| Eventos por tipo | `add_to_cart` 14, `purchase` 6, `view` 40 |
| Produtos por categoria | `eletronicos` 4, `livros` 3, `moda` 3 |
| Receita por categoria | `livros` 885,52; `eletronicos` 679,58; `moda` 251,16 |
| Usuários com compra | 6 |
| Acurácia do modelo (`ml`) | 0,9444 |
| Sentimento (`nlp`) | `neg` 10, `neu` 3, `pos` 2 |

Os valores foram obtidos por uma referência em Python puro sobre `data/amostra/` (que reproduz as regras de
cada estágio) e são os que os testes `tests/test_spark.py` esperam dos estágios Spark.
O estágio `ml` foi executado aqui com scikit-learn sobre features recalculadas dos eventos (mesma fórmula do `features.parquet`),
o que dá o 0,9444 (versão do scikit-learn do ambiente de desenvolvimento, 1.9.1, diferente da fixada, 1.4.2).

## Resultados em escala (seed 42, 5.000.000 eventos)

Calculados por `scripts/estatisticas_escala.py` (streaming, mesma sequência do gerador). Devem coincidir com a gold do Glue,
e conferir isso no Athena é a verificação cruzada recomendada.

| Item | Resultado |
|---|---|
| Eventos por tipo | `add_to_cart` 1.497.651; `purchase` 500.338; `view` 3.002.011 |
| Receita por categoria | casa 25.766.547,13; eletronicos 25.745.953,17; moda 25.674.345,26; livros 25.315.759,77; esporte 25.076.682,32 |
| Usuários com compra | 50 (todos) |
| Acurácia do modelo | 0,8112 (árvore com 644.969 folhas e profundidade 143) |
| Sentimento | `neg` 416.584; `neu` 416.760; `pos` 416.656 |

## Avaliação crítica do modelo

**Linha de base escolhida: classificador de maioria** (prever sempre "não comprou"). Justificativa: o rótulo é desbalanceado
(10,0% de positivos em escala e 11,1% no conjunto de teste da amostra), e a acurácia só tem sentido se superar o que se obtém sem aprender nada.

| Conjunto | Árvore de decisão | Maioria |
|---|---|---|
| Amostra (teste de 18 linhas) | 0,9444 | 0,8889 |
| Escala (teste de 1,5 M linhas) | **0,8112** | **0,9000** |

Em escala o modelo é **pior que a linha de base** em 8,9 pontos percentuais. O motivo está no gerador: `event_type` é sorteado
independentemente de `price`, `price_ratio` e `user_id`, então as features não carregam informação sobre o rótulo.
A árvore, sem limite de profundidade, memoriza ruído (profundidade 143, quase 645 mil folhas) e erra mais que a maioria.
Isso é sobreajuste (*overfitting*) típico. Na amostra, a vantagem aparente (0,9444 contra 0,8889) equivale a **1 acerto a mais em 18**,
sem significância estatística.

Melhorias: limitar `max_depth`/`min_samples_leaf`, trocar a métrica para precisão, revocação, F1 e AUC-PR (a acurácia esconde o desbalanceamento),
usar validação cruzada e, principalmente, features que existam antes da compra (sessão, histórico do usuário, tempo no produto).

**Por que `event_type_idx` não pode ser feature:** `converteu` vale 1 exatamente quando `event_type == "purchase"`, e `event_type_idx` é a
codificação numérica de `event_type` (`view`=0, `add_to_cart`=1, `purchase`=2). Ela contém o rótulo, ou seja, há **vazamento de alvo**
(*target leakage*): o modelo atingiria 100% de acurácia por regra trivial e não aprenderia nada utilizável, pois em produção o tipo do evento só é
conhecido depois do desfecho que se quer prever.

## Sentimento calculado versus `rating`

Média do `rating` por sentimento do léxico:

| Sentimento | Amostra (15 reviews) | Escala (1,25 M reviews) |
|---|---|---|
| `neg` | 1,50 | 1,501 |
| `neu` | 3,00 | 3,000 |
| `pos` | 4,00 | 4,500 |

A relação é monotônica e forte: quanto mais positivo o léxico, maior a nota. Em escala `neu` é sempre nota 3, `neg` é 1 ou 2 e `pos` é 4 ou 5.
Essa concordância é quase perfeita porque o gerador escolhe `rating` a partir do sentimento da frase, e não porque o léxico seja bom em texto real.
Na escala, as frases `neg` e `pos` e `neu` são sorteadas de modo uniforme, por isso cada classe tem 1/3 dos dados.

## Limitações do sentimento por léxico e melhorias

- **Negação:** "nao recomendo" tem 1 token negativo e 1 positivo e cai em `neu`, quando o sentido é negativo. Na amostra, "pessimo quebrou rapido nao recomendo" só
  é `neg` pela contagem de 3 negativos contra 1.
- **Cobertura e flexão:** o léxico é pequeno e exato (`rapida` está, `rapido` não); sinônimos, gírias e erros de digitação ficam de fora.
- **Ironia, contexto e intensidade** não são capturados, e todos os tokens pesam igual.
- **Domínio fechado:** só 9 frases distintas; o resultado em texto real seria pior.

O que melhoraria: tratar negação (janela de 2–3 tokens), normalizar acentos e radicais, ponderar termos (TF-IDF ou léxico com pesos), e
treinar um classificador supervisionado usando `rating` como rótulo, avaliado em dados separados, ou usar um modelo de linguagem em português.
