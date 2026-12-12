# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "scipy", "matplotlib"]
# ///
"""Análise 3 (H2): o Qwen 9b interpreta melhor do que o Qwen 4b?

Compara as notas dos dois modelos nas mesmas imagens com o teste de Wilcoxon pareado.

Uso: uv run analise_3_modelos.py [--juiz llama3.1:8b] [--prompt v3]
"""
from pathlib import Path

import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

import comum

RED, GRAY = "#ec4647", "#d9d9d9"


def plot_models(wins: dict[str, int], path: Path, judge: str) -> None:
    fig, ax = plt.subplots(figsize=(9, 2.2))
    total, left = sum(wins.values()), 0
    for (label, count), color, ink in zip(wins.items(), (comum.BLUE, GRAY, RED), ("white", comum.INK, "white")):
        if not count:
            continue
        ax.barh(0, count, left=left, color=color, height=0.6, edgecolor="white", linewidth=1.5, label=label)
        if count / total >= 0.05:
            ax.text(left + count / 2, 0, f"{count}\n{100 * count / total:.0f}%", ha="center", va="center",
                    color=ink, fontsize=10)
        left += count
    ax.set_xlim(0, total)
    ax.axis("off")
    fig.suptitle("Qual modelo recebeu a maior nota em cada imagem", x=0.01, ha="left", fontsize=13,
                 fontweight="bold")
    fig.tight_layout(rect=(0, 0.08, 1, 0.8))
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, ncols=3, loc="upper left", bbox_to_anchor=(0, 0.88), frameon=False,
               fontsize=9, handlelength=1)
    comum.save_figure(fig, path, f"{total} imagens. Juiz: {judge}.")


def main() -> None:
    df, lines, judge, out = comum.start()
    large, small = df[comum.LARGE], df[comum.SMALL]
    diff = large - small
    wins = {"9b melhor": int((diff > 0).sum()), "Empate": int((diff == 0).sum()), "4b melhor": int((diff < 0).sum())}
    plot_models(wins, out / "3_modelos.png", judge)
    lines += ["| Resultado | Imagens |", "|---|---|", *(f"| {k} | {v} |" for k, v in wins.items()), "",
              f"- Diferença média (9b − 4b): {comum.num(diff.mean(), 2)} ponto."]
    if (diff != 0).any():
        lines.append(f"- Teste de Wilcoxon pareado, bilateral, sem os empates: {comum.p_text(wilcoxon(large, small).pvalue)}.")
    else:
        lines.append("- Todas as notas empataram, então não há teste a fazer.")
    comum.save_summary("Análise 3 (H2): Qwen 9b contra Qwen 4b", lines, out / "3_modelos.md")


if __name__ == "__main__":
    main()
