"""Estágio api: serviço HTTP somente leitura sobre as saídas dos estágios.

Usa ``ThreadingHTTPServer`` (biblioteca padrão): processo próprio, uma thread
por conexão, sem dependências extras e sem rede externa.
"""
from __future__ import annotations

import json
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .comum import ler_csv, log

ARQUIVOS = (
    "revenue_by_category.csv",
    "top_categories.csv",
    "dashboard_dataset.csv",
    "pipeline_summary.json",
)


class Dados:
    """Conteúdo carregado uma única vez na inicialização (somente leitura)."""

    def __init__(self, diretorio: Path) -> None:
        faltando = [a for a in ARQUIVOS if not (diretorio / a).is_file()]
        if faltando:
            raise FileNotFoundError(f"arquivos ausentes em {diretorio}: {', '.join(faltando)}")
        receita = ler_csv(diretorio / "revenue_by_category.csv")
        self.receita = sorted(
            ({"category": r["category"], "revenue": f"{float(r['revenue']):.2f}"} for r in receita),
            key=lambda r: r["category"],
        )
        self.receita_por_nome = {r["category"]: r for r in self.receita}
        self.top = sorted(
            (
                {
                    "category": r["category"],
                    "revenue": r["revenue"],
                    "rank": int(r["rank"]),
                    "pct_share": r["pct_share"],
                }
                for r in ler_csv(diretorio / "dashboard_dataset.csv")
            ),
            key=lambda r: r["rank"],
        )
        self.resumo = json.loads((diretorio / "pipeline_summary.json").read_text(encoding="utf-8"))
        ler_csv(diretorio / "top_categories.csv")  # valida o arquivo


def _fabricar_handler(dados: Dados):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "MercadoFacilAPI/1.0"

        def log_message(self, formato, *args):  # log em português, no stderr
            log("api: " + (formato % args))

        def _responder(self, status: int, corpo, extra: dict | None = None) -> None:
            bruto = json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(bruto)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(bruto)

        def _rota(self):
            """Retorna (existe, resposta) para o caminho atual."""
            caminho = urlsplit(self.path).path
            if caminho == "/health":
                return True, (200, {"status": "ok"})
            if caminho == "/receita-por-categoria":
                return True, (200, dados.receita)
            if caminho.startswith("/receita-por-categoria/"):
                nome = unquote(caminho[len("/receita-por-categoria/"):])
                item = dados.receita_por_nome.get(nome)
                if item is None or "/" in nome:
                    return True, (404, {"erro": f"categoria não encontrada: {nome}"})
                return True, (200, item)
            if caminho == "/top-categorias":
                return True, (200, dados.top)
            if caminho == "/resumo":
                return True, (200, dados.resumo)
            return False, (404, {"erro": f"caminho não encontrado: {caminho}"})

        def do_GET(self):
            _, (status, corpo) = self._rota()
            self._responder(status, corpo)

        def _nao_permitido(self):
            existe, (status, corpo) = self._rota()
            if not existe:
                self._responder(status, corpo)
                return
            self._responder(
                405, {"erro": f"método não permitido: {self.command}"}, {"Allow": "GET"}
            )

        do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_HEAD = _nao_permitido

    return Handler


def criar_servidor(diretorio: str, porta: int = 8000, host: str = "0.0.0.0") -> ThreadingHTTPServer:
    dados = Dados(Path(diretorio))
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer.request_queue_size = 128
    return ThreadingHTTPServer((host, porta), _fabricar_handler(dados))


def executar(input_path: str, porta: int = 8000) -> None:
    servidor = criar_servidor(input_path, porta)

    def encerrar(*_):
        threading.Thread(target=servidor.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, encerrar)
    signal.signal(signal.SIGINT, encerrar)
    log(f"api: escutando em 0.0.0.0:{porta}")
    try:
        servidor.serve_forever()
    finally:
        servidor.server_close()
        log("api: encerrada")
