"""Apaga todos os resultados gerados pelo experimento, após confirmação.

Apaga as respostas do Qwen (parte 1), as notas dos juízes (parte 2) e os resumos
e gráficos (parte 3). Não toca em dados, imagens, código, documentos, avaliações
humanas nem na revisão das referências.

Uso: python3 limpar_experimento.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGETS = [
    (HERE / "parte-1" / "resultados_qwen_notes.json", "respostas do Qwen"),
    (HERE / "parte-2" / "resultados_juiz.json", "notas dos juízes"),
    (HERE / "parte-3" / "resultados", "resumos e gráficos"),
]
CONFIRMATION = "APAGAR"


def count(path: Path) -> str:
    if path.is_dir():
        return f"{sum(p.is_file() for p in path.rglob('*'))} arquivos"
    try:
        return f"{len(json.loads(path.read_text(encoding='utf-8')))} registros"
    except ValueError:
        return "conteúdo ilegível"


def main() -> None:
    found = [(path, label) for path, label in TARGETS if path.exists()]
    if not found:
        print("Não há resultados para apagar.")
        return

    print("Serão apagados, sem possibilidade de recuperação:\n")
    for path, label in found:
        print(f"  - {path.relative_to(HERE)}: {label} ({count(path)})")
    print("\nFeche antes os scripts que estiverem rodando: eles podem recriar os arquivos.")

    try:
        answer = input(f"\nPara confirmar, digite {CONFIRMATION}: ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
        print()
    if answer.strip() != CONFIRMATION:
        print("Cancelado. Nada foi apagado.")
        return

    for path, _ in found:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        print(f"Apagado: {path.relative_to(HERE)}")


if __name__ == "__main__":
    main()
