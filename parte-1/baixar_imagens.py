"""Baixa as imagens do VisMet listadas em data.json para a pasta data/images/ na raiz do projeto."""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
IMAGES = DATA / "images"


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


IMAGES.mkdir(exist_ok=True)
failures = []
for item in json.loads((DATA / "data.json").read_text(encoding="utf-8")):
    dest = IMAGES / Path(item["image_filename"]).name
    if dest.exists():
        continue
    try:
        html = get(item["source_url"]).decode("utf-8", "replace")
        src = re.search(r'class="singleImage"><img src="\s*([^"]+)"', html).group(1).strip()
        data = get(urllib.parse.quote(src, safe=":/%"))
        if not data.startswith((b"\xff\xd8", b"\x89PNG", b"GIF8")):
            raise ValueError("resposta não é uma imagem")
        dest.write_bytes(data)
    except Exception as exc:
        failures.append(item["id"])
        print(f"ID {item['id']}: {exc}", flush=True)
    time.sleep(0.2)
print(f"{len(list(IMAGES.iterdir()))} imagens em {IMAGES}; falhas: {failures}")
