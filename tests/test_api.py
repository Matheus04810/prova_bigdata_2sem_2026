import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pytest

from mercadofacil.api import criar_servidor


@pytest.fixture()
def servidor(tmp_path):
    (tmp_path / "revenue_by_category.csv").write_text("category,revenue\nmoda,251.16\nlivros,885.52\neletronicos,679.58\n")
    (tmp_path / "top_categories.csv").write_text("category,revenue,rank\nlivros,885.52,1\neletronicos,679.58,2\nmoda,251.16,3\n")
    (tmp_path / "dashboard_dataset.csv").write_text(
        "category,revenue,rank,pct_share\nlivros,885.52,1,48.76\neletronicos,679.58,2,37.42\nmoda,251.16,3,13.83\n")
    (tmp_path / "pipeline_summary.json").write_text(json.dumps({"top_category": "livros", "ml_accuracy": 0.9}))
    srv = criar_servidor(str(tmp_path), 0, "127.0.0.1")
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def chamar(url, metodo="GET"):
    req = urllib.request.Request(url, method=metodo, data=b"" if metodo == "POST" else None)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read()), r.headers
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read()), e.headers


def test_health(servidor):
    s, corpo, h = chamar(servidor + "/health")
    assert (s, corpo) == (200, {"status": "ok"})
    assert "utf-8" in h["Content-Type"]


def test_receita_lista_ordenada(servidor):
    s, corpo, _ = chamar(servidor + "/receita-por-categoria")
    assert s == 200
    assert [c["category"] for c in corpo] == ["eletronicos", "livros", "moda"]
    assert corpo[0] == {"category": "eletronicos", "revenue": "679.58"}


def test_receita_por_categoria_e_404(servidor):
    assert chamar(servidor + "/receita-por-categoria/livros")[:2] == (200, {"category": "livros", "revenue": "885.52"})
    s, corpo, _ = chamar(servidor + "/receita-por-categoria/casa")
    assert s == 404 and "erro" in corpo


def test_top_e_resumo(servidor):
    s, corpo, _ = chamar(servidor + "/top-categorias")
    assert s == 200 and corpo[0] == {"category": "livros", "pct_share": "48.76", "rank": 1, "revenue": "885.52"}
    assert chamar(servidor + "/resumo")[1]["top_category"] == "livros"


def test_404_e_405(servidor):
    s, corpo, _ = chamar(servidor + "/nada")
    assert s == 404 and "erro" in corpo
    s, corpo, _ = chamar(servidor + "/health", "POST")
    assert s == 405 and "erro" in corpo


def test_concorrencia(servidor):
    with ThreadPoolExecutor(32) as ex:
        resultados = list(ex.map(lambda _: chamar(servidor + "/top-categorias")[0], range(200)))
    assert set(resultados) == {200}


def test_inicializacao_falha_sem_arquivos(tmp_path):
    with pytest.raises(FileNotFoundError):
        criar_servidor(str(tmp_path), 0, "127.0.0.1")
