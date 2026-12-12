# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "scipy", "matplotlib"]
# ///
"""Análise 2 (H1): os modelos interpretam melhor anúncios do que charges e arte?

A nota de cada imagem é a média dos dois modelos. Compara os grupos com o teste de
Mann-Whitney e corrige os valores-p pelo método de Holm.

Uso: uv run analise_2_contextos.py [--juiz llama3.1:8b] [--prompt v3]
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import mannwhitneyu

import comum

BANDS = ["1-2", "3-4", "5-6", "7-8", "9-10"]
# Uma só cor, do claro ao escuro, porque as faixas têm ordem.
BAND_COLORS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
BAND_INKS = ["#191919", "#191919", "#ffffff", "#ffffff", "#ffffff"]
SHORT_NOTE = 6  # palavras; referências curtas costumam ser só um rótulo


def plot_contexts(df: pd.DataFrame, path: Path, judge: str) -> None:
    groups = [c for c in comum.CONTEXT_ORDER if (df.contexto == c).any()]
    fig, ax = plt.subplots(figsize=(9, 1.6 + 0.75 * len(groups)))
    for y, context in enumerate(groups):
        # As notas dos dois modelos entram juntas.
        scores = df.loc[df.contexto == context, list(comum.MODELS)].to_numpy().ravel()
        left = 0.0
        for b in range(len(BANDS)):
            share = 100 * sum((s - 1) // 2 == b for s in scores) / len(scores)
            ax.barh(y, share, left=left, color=BAND_COLORS[b], height=0.6, edgecolor="white", linewidth=1.5,
                    label=BANDS[b] if y == 0 else None)
            if share >= 5:
                ax.text(left + share / 2, y, f"{share:.0f}%", ha="center", va="center",
                        fontsize=9, color=BAND_INKS[b])
            left += share
    ax.set_yticks(range(len(groups)), [f"{c}\n{(df.contexto == c).sum()} imagens" for c in groups], color=comum.INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    fig.suptitle("Notas por contexto da imagem", x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 0.88))
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, title="Faixa de nota", ncols=5, loc="upper right", frameon=False,
               fontsize=9, title_fontsize=9, columnspacing=1.2, handlelength=1)
    comum.save_figure(fig, path, f"% das notas dos dois modelos. Juiz: {judge}.")


def compare_contexts(df: pd.DataFrame) -> list[dict]:
    """Anúncios contra charges e contra arte, com correção de Holm para os dois testes."""
    ads = df.loc[df.contexto == "Anúncios", "media"]
    tests = []
    for other in ("Charges", "Arte"):
        group = df.loc[df.contexto == other, "media"]
        if len(ads) and len(group):
            u, p = mannwhitneyu(ads, group, alternative="two-sided")
            tests.append({"grupo": other, "n_anuncios": len(ads), "n": len(group),
                          "chance": u / (len(ads) * len(group)), "p": p})
    running = 0.0
    for rank, test in enumerate(sorted(tests, key=lambda t: t["p"])):
        running = max(running, min(1.0, test["p"] * (len(tests) - rank)))
        test["p_holm"] = running
    return tests


def context_lines(tests: list[dict]) -> list[str]:
    if not tests:
        return ["Ainda não há imagens de charges ou arte para comparar."]
    lines = ["| Anúncios contra | Imagens | Chance de o anúncio ter nota maior | Valor-p (Holm) |",
             "|---|---|---|---|"]
    for t in tests:
        lines.append(f"| {t['grupo']} | {t['n_anuncios']} × {t['n']} | {100 * t['chance']:.0f}% | {comum.p_text(t['p_holm'])} |")
    return lines


def main() -> None:
    df, lines, judge, out = comum.start()
    plot_contexts(df, out / "2_contextos.png", judge)
    lines += ["A nota de cada imagem é a média dos dois modelos. Teste de Mann-Whitney bilateral.", "",
              "| Contexto | Imagens | Mediana |", "|---|---|---|"]
    for context in comum.CONTEXT_ORDER:
        group = df.loc[df.contexto == context, "media"]
        if len(group):
            lines.append(f"| {context} | {len(group)} | {comum.num(group.median())} |")
    lines += ["", *context_lines(compare_contexts(df)), "",
              "50% significa que não há diferença; empates contam pela metade.", "",
              f"**Conferência sem as referências de até {SHORT_NOTE} palavras**, que são raras nos anúncios:", "",
              *context_lines(compare_contexts(df[df.palavras > SHORT_NOTE]))]
    comum.save_summary("Análise 2 (H1): anúncios contra charges e arte", lines, out / "2_contextos.md")


if __name__ == "__main__":
    main()
