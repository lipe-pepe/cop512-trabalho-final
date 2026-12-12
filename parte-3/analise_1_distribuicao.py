# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "scipy", "matplotlib"]
# ///
"""Análise 1: quão bem os modelos interpretam as metáforas visuais?

Conta quantas imagens receberam cada nota e calcula a mediana de cada modelo.

Uso: uv run analise_1_distribuicao.py [--juiz llama3.1:8b] [--prompt v3]
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import comum


def plot_distribution(df: pd.DataFrame, path: Path, judge: str) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, (model, label) in zip(axes, comum.MODELS.items()):
        counts = df[model].value_counts().reindex(range(1, 11), fill_value=0)
        ax.bar(counts.index, counts.values, color=comum.BLUE, width=0.7)
        for score, count in counts.items():
            if count:
                ax.annotate(str(count), (score, count), xytext=(0, 3), textcoords="offset points",
                            ha="center", fontsize=9)
        ax.set_title(f"{label}: mediana {comum.num(df[model].median())}", loc="left", fontsize=11, fontweight="bold")
        ax.set_xticks(range(1, 11))
        ax.set_yticks([])
        ax.set_xlabel("Nota")
    axes[0].set_ylabel("Imagens")
    axes[0].margins(y=0.12)
    fig.suptitle("Quantidade de imagens por nota", x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    comum.save_figure(fig, path, f"{len(df)} imagens. Juiz: {judge}.")


def main() -> None:
    df, lines, judge, out = comum.start()
    plot_distribution(df, out / "1_distribuicao.png", judge)
    lines += ["| Modelo | " + " | ".join(map(str, range(1, 11))) + " | Mediana |", "|---" * 12 + "|"]
    for model, label in comum.MODELS.items():
        counts = df[model].value_counts().reindex(range(1, 11), fill_value=0)
        lines.append(f"| {label} | " + " | ".join(map(str, counts)) + f" | {comum.num(df[model].median())} |")
    lines += ["", "Os números de 1 a 10 são as notas, e cada célula é a quantidade de imagens."]
    comum.save_summary("Análise 1: quão bem os modelos interpretam", lines, out / "1_distribuicao.md")


if __name__ == "__main__":
    main()
