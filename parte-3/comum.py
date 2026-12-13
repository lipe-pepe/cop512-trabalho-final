"""Leitura dos dados e funções usadas pelas três análises. Não é para rodar diretamente."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE.parent / "data" / "data.json"
NOTES_PATH = HERE.parent / "parte-1" / "resultados_qwen_notes.json"
JUDGE_PATH = HERE.parent / "parte-2" / "resultados_juiz.json"
REVIEW_PATH = HERE / "referencias_para_revisar.csv"
OUTPUT_DIR = HERE / "resultados"

MODELS = {"qwen3.5:4b": "Qwen 4b", "qwen3.5:9b": "Qwen 9b"}
SMALL, LARGE = MODELS
CONTEXTS = {
    "Advertising (Commercial)": "Anúncios",
    "Advertising (Social Campaign)": "Anúncios",
    "Political Cartoons": "Charges",
    "Art (Illustration)": "Arte",
    "Art (Graffiti)": "Arte",
    "Art (Photograph)": "Arte",
}
CONTEXT_ORDER = ["Anúncios", "Charges", "Arte"]

BLUE = "#257de0"
INK, MUTED = "#191919", "#666666"
FOOTER = ""  # texto extra no rodapé dos gráficos

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 10, "text.color": INK,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.edgecolor": "#bbbbbb", "ytick.major.size": 0, "xtick.major.size": 0,
    "savefig.dpi": 200, "savefig.facecolor": "white",
})


def num(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def p_text(p: float) -> str:
    return "p < 0,001" if p < 0.001 else f"p = {num(p, 3)}"


def load_removed() -> tuple[set[int], int]:
    """Imagens a excluir e quantas ainda estão sem decisão na revisão."""
    with REVIEW_PATH.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    decisions = {int(r["imageId"]): r["decisao"].strip().lower() for r in rows}
    invalid = {d for d in decisions.values()} - {"", "manter", "remover"}
    if invalid:
        raise SystemExit(f"Decisão inválida em {REVIEW_PATH.name}: {invalid}. Use manter ou remover.")
    removed = {i for i, d in decisions.items() if d == "remover"}
    return removed, sum(d == "" for d in decisions.values())


def load_scores(judge: str, prompt: str) -> tuple[pd.DataFrame, list[str]]:
    """Uma linha por imagem, com a nota de cada modelo, e os avisos sobre o que ficou fora."""
    removed, undecided = load_removed()
    images = {}
    for item in json.loads(DATA_PATH.read_text(encoding="utf-8")):
        note = ((item.get("metadata") or {}).get("notes") or "").strip()
        if note.lower() not in ("", "none"):
            images[int(item["id"])] = {
                "contexto": CONTEXTS[item["classification"]["context"]],
                "palavras": len(note.split()),
            }
    total = len(images)
    images = {i: v for i, v in images.items() if i not in removed}

    # Só vale a avaliação feita sobre a resposta atual do Qwen.
    current = {
        (r["imageId"], r["version"]): r["generatedNote"]
        for r in json.loads(NOTES_PATH.read_text(encoding="utf-8"))
        if r["status"] == "success"
    }
    scores = {}
    for r in json.loads(JUDGE_PATH.read_text(encoding="utf-8")):
        key = (r["imageId"], r["version"])
        if (r["judge"] == judge and r.get("promptVersion", "v1") == prompt
                and key in current and current[key] == r["generatedNote"]):
            scores[key] = r["score"]

    rows = [
        {"imageId": i, **v, **{m: scores[i, m] for m in MODELS}}
        for i, v in images.items() if all((i, m) in scores for m in MODELS)
    ]
    if not rows:
        raise SystemExit(f"Nenhuma imagem com nota nos dois modelos para {judge} ({prompt}).")
    df = pd.DataFrame(rows)
    df["media"] = df[list(MODELS)].mean(axis=1)

    notices = [f"{total} imagens têm referência humana; {len(removed)} foram removidas na revisão."]
    missing = len(images) - len(df)
    if missing:
        notices.append(f"**Dados incompletos:** {missing} imagens ficaram fora por não terem nota nos dois modelos.")
    if undecided:
        notices.append(f"**Revisão pendente:** {undecided} referências sem decisão foram mantidas.")
    return df, notices


def start() -> tuple[pd.DataFrame, list[str], str, Path]:
    """Lê as opções e os dados. Devolve notas, cabeçalho do resumo, juiz e pasta de saída."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--juiz", default="llama3.1:8b")
    ap.add_argument("--prompt", default="v3", help="versão do prompt do juiz")
    args = ap.parse_args()
    df, notices = load_scores(args.juiz, args.prompt)
    out = OUTPUT_DIR / args.juiz.replace(":", "-").replace("/", "-")
    out.mkdir(parents=True, exist_ok=True)
    header = [f"Juiz: `{args.juiz}`, prompt {args.prompt}. Imagens analisadas: {len(df)}.", ""]
    return df, header + [f"- {n}" for n in notices] + [""], args.juiz, out


def save_summary(title: str, lines: list[str], path: Path) -> None:
    text = "\n".join([f"# {title}", "", *lines]) + "\n"
    path.write_text(text, encoding="utf-8")
    print(text)
    print(f"Resumo e gráfico em {path.parent}")


def save_figure(fig, path: Path, note: str) -> None:
    fig.text(0.01, 0.01, f"{note} {FOOTER}".strip(), fontsize=8, color=MUTED, ha="left", va="bottom")
    fig.savefig(path)
    plt.close(fig)
