"""Gera os gráficos de docs/img a partir das saídas dos estágios.

Uso: python scripts/gerar_graficos.py --dados <dir com dashboard_dataset.csv e event_counts.csv> --saida docs/img
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AZUL, CINZA = "#2a6fb0", "#9aa5b1"


def ler(caminho: Path) -> list[dict]:
    with caminho.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def grafico_receita(linhas: list[dict], destino: Path) -> None:
    linhas = sorted(linhas, key=lambda r: int(r["rank"]), reverse=True)
    fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
    barras = ax.barh([r["category"] for r in linhas], [float(r["revenue"]) for r in linhas], color=AZUL)
    for b, r in zip(barras, linhas):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  R$ {float(r['revenue']):.2f} ({r['pct_share']}%)", va="center", fontsize=8)
    ax.set_xlabel("Receita (R$)")
    ax.set_title("Receita por categoria (amostra)", loc="left", fontsize=11)
    ax.set_xlim(0, max(float(r["revenue"]) for r in linhas) * 1.45)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    fig.savefig(destino)
    plt.close(fig)


def grafico_funil(linhas: list[dict], destino: Path) -> None:
    ordem = ["view", "add_to_cart", "purchase"]
    dados = {r["event_type"]: int(r["count"]) for r in linhas}
    vals = [dados.get(t, 0) for t in ordem]
    fig, ax = plt.subplots(figsize=(7, 3.2), dpi=150)
    barras = ax.bar(ordem, vals, color=[AZUL, CINZA, AZUL])
    for b, v in zip(barras, vals):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v}\n({v / vals[0] * 100:.1f}% das views)", ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("Eventos")
    ax.set_ylim(0, max(vals) * 1.3)
    ax.set_title("Funil de conversão (amostra)", loc="left", fontsize=11)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    fig.savefig(destino)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    grafico_receita(ler(a.dados / "dashboard_dataset.csv"), a.saida / "receita_por_categoria.png")
    grafico_funil(ler(a.dados / "event_counts.csv"), a.saida / "funil_conversao.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
