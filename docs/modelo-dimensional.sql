-- Modelo dimensional da MercadoFacil (esquema estrela, SQL ANSI; testado em SQLite).

CREATE TABLE dim_data (
    data_key   INTEGER PRIMARY KEY,      -- AAAAMMDD
    data_iso   TEXT    NOT NULL,
    ano        INTEGER NOT NULL,
    mes        INTEGER NOT NULL,
    ano_mes    TEXT    NOT NULL,         -- AAAA-MM
    dia_semana INTEGER NOT NULL
);

CREATE TABLE dim_usuario (
    usuario_key INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL UNIQUE  -- chave natural (pseudonimizada em produção)
);

CREATE TABLE dim_produto (
    produto_key    INTEGER PRIMARY KEY,  -- chave substituta
    product_id     INTEGER NOT NULL,     -- chave natural
    titulo         TEXT    NOT NULL,
    categoria      TEXT    NOT NULL,
    marca          TEXT    NOT NULL,
    preco_catalogo REAL    NOT NULL,
    vigencia_ini   TEXT    NOT NULL,     -- SCD tipo 2: preço/categoria mudam ao longo do tempo
    vigencia_fim   TEXT,
    atual          INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE dim_tipo_evento (
    tipo_evento_key INTEGER PRIMARY KEY,
    event_type      TEXT    NOT NULL UNIQUE,   -- view, add_to_cart, purchase
    etapa_funil     INTEGER NOT NULL           -- 1, 2, 3
);

-- Grão: um evento de comportamento (uma linha de events).
CREATE TABLE fato_evento (
    event_id        TEXT    PRIMARY KEY,       -- dimensão degenerada
    data_key        INTEGER NOT NULL REFERENCES dim_data (data_key),
    usuario_key     INTEGER NOT NULL REFERENCES dim_usuario (usuario_key),
    produto_key     INTEGER NOT NULL REFERENCES dim_produto (produto_key),
    tipo_evento_key INTEGER NOT NULL REFERENCES dim_tipo_evento (tipo_evento_key),
    ts              INTEGER NOT NULL,
    preco           REAL    NOT NULL,          -- preço no momento do evento
    qtd_evento      INTEGER NOT NULL DEFAULT 1,
    receita         REAL    NOT NULL           -- = preco se purchase, senão 0 (aditiva)
);

-- Grão: uma avaliação (uma linha de reviews).
CREATE TABLE fato_avaliacao (
    review_id  TEXT    PRIMARY KEY,
    produto_key INTEGER NOT NULL REFERENCES dim_produto (produto_key),
    rating     INTEGER NOT NULL,               -- medida não aditiva (usar média)
    qtd_tokens INTEGER NOT NULL,
    sentimento TEXT    NOT NULL                -- pos, neu, neg (léxico)
);

-- Pergunta de negócio: em cada mês, qual categoria converte melhor visualização em compra
-- e quanto ela fatura?
SELECT d.ano_mes,
       p.categoria,
       SUM(CASE WHEN t.event_type = 'view' THEN 1 ELSE 0 END)     AS visualizacoes,
       SUM(CASE WHEN t.event_type = 'purchase' THEN 1 ELSE 0 END) AS compras,
       ROUND(1.0 * SUM(CASE WHEN t.event_type = 'purchase' THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN t.event_type = 'view' THEN 1 ELSE 0 END), 0), 4) AS taxa_conversao,
       ROUND(SUM(f.receita), 2)                                   AS receita
FROM fato_evento f
JOIN dim_data        d ON d.data_key        = f.data_key
JOIN dim_produto     p ON p.produto_key     = f.produto_key
JOIN dim_tipo_evento t ON t.tipo_evento_key = f.tipo_evento_key
GROUP BY d.ano_mes, p.categoria
ORDER BY d.ano_mes, taxa_conversao DESC, p.categoria;
