"""Cria o DDL de docs/modelo-dimensional.sql no SQLite, carrega a amostra e roda a consulta."""
import sqlite3
from datetime import datetime, timezone

import referencia as ref
from conftest import RAIZ


def test_modelo_dimensional_na_amostra():
    sql = (RAIZ / "docs" / "modelo-dimensional.sql").read_text(encoding="utf-8")
    ddl, consulta = sql.split("-- Pergunta de negócio", 1)
    con = sqlite3.connect(":memory:")
    con.executescript(ddl)
    con.executemany("INSERT INTO dim_tipo_evento VALUES (?,?,?)", [(1, "view", 1), (2, "add_to_cart", 2), (3, "purchase", 3)])
    tipo = {"view": 1, "add_to_cart": 2, "purchase": 3}
    for p in ref.produtos():
        con.execute("INSERT INTO dim_produto VALUES (?,?,?,?,?,?,?,NULL,1)",
                    (p["product_id"], p["product_id"], p["title"], p["category"], p["brand"], p["price"], "2024-01-01"))
    usuarios, datas = {}, {}
    for e in ref.eventos():
        d = datetime.fromtimestamp(e["ts"], timezone.utc)
        dk = int(d.strftime("%Y%m%d"))
        if dk not in datas:
            datas[dk] = 1
            con.execute("INSERT INTO dim_data VALUES (?,?,?,?,?,?)",
                        (dk, d.date().isoformat(), d.year, d.month, d.strftime("%Y-%m"), d.weekday()))
        uk = usuarios.setdefault(e["user_id"], len(usuarios) + 1)
        con.execute("INSERT OR IGNORE INTO dim_usuario VALUES (?,?)", (uk, e["user_id"]))
        con.execute("INSERT INTO fato_evento VALUES (?,?,?,?,?,?,?,1,?)",
                    (e["event_id"], dk, uk, e["product_id"], tipo[e["event_type"]], e["ts"], e["price"],
                     e["price"] if e["event_type"] == "purchase" else 0.0))
    linhas = con.execute(consulta.split("\n", 1)[1].strip().rstrip(";")).fetchall()
    receita = {r[1]: r[5] for r in linhas}
    esperado = ref.receita_por_categoria()
    assert receita.keys() == esperado.keys()
    assert all(abs(receita[c] - esperado[c]) < 0.011 for c in esperado)
