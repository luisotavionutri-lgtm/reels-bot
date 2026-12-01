"""Busca um vídeo no Pixabay pelo termo do tema e baixa.

Uso: python scripts/pixabay.py "<termo em inglês>" <saida.mp4>
Precisa da variável de ambiente PIXABAY_API_KEY.
Prefere vídeos verticais; se não houver, usa horizontal (o render recorta para 9:16).
"""
import os
import random
import sys

import requests

API = "https://pixabay.com/api/videos/"


def melhor_arquivo(hit):
    # Do maior para o menor, pega o primeiro com link válido até ~1920px
    for tam in ("large", "medium", "small"):
        f = hit["videos"].get(tam) or {}
        if f.get("url") and f.get("width", 0) <= 2160:
            return f
    return None


def buscar(termo, saida):
    params = {
        "key": os.environ["PIXABAY_API_KEY"].strip(),
        "q": termo[:100],
        "safesearch": "true",
        "per_page": 50,
    }
    r = requests.get(API, params=params, timeout=30)
    r.raise_for_status()
    hits = [h for h in r.json().get("hits", []) if h.get("duration", 0) >= 6]
    if not hits:
        raise SystemExit(f"Nenhum vídeo encontrado para '{termo}'")

    candidatos = []
    for h in hits:
        f = melhor_arquivo(h)
        if f:
            vertical = f["height"] > f["width"]
            candidatos.append((vertical, h, f))
    verticais = [c for c in candidatos if c[0]]
    _, hit, arq = random.choice((verticais or candidatos)[:15])

    with requests.get(arq["url"], stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(saida, "wb") as f:
            for bloco in resp.iter_content(1 << 20):
                f.write(bloco)
    print(f"Fundo: {hit['pageURL']} ({arq['width']}x{arq['height']})")


if __name__ == "__main__":
    buscar(sys.argv[1], sys.argv[2])
