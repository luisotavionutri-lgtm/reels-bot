"""Busca um vídeo no Pixabay ligado ao tema e baixa.

Uso: python scripts/pixabay.py "<termo 1> | <termo 2> | <termo 3>" <saida.mp4>
Precisa da variável de ambiente PIXABAY_API_KEY.
Tenta os termos em ordem. Ranqueia os vídeos pelas tags que batem com o termo,
descarta preto e branco e sorteia só entre os 3 mais relevantes.
"""
import os
import random
import sys

import requests

API = "https://pixabay.com/api/videos/"
SEM_COR = {"black and white", "monochrome", "grayscale", "black-and-white", "b&w", "noir"}


def melhor_arquivo(hit):
    # Do maior para o menor, pega o primeiro com link válido até ~1920px
    for tam in ("large", "medium", "small"):
        f = hit["videos"].get(tam) or {}
        if f.get("url") and f.get("width", 0) <= 2160:
            return f
    return None


def pontuar(hit, palavras):
    tags = {t.strip().lower() for t in hit.get("tags", "").split(",")}
    if tags & SEM_COR:
        return -1
    texto = " ".join(tags)
    return sum(p in texto for p in palavras)


def candidatos(termo):
    params = {
        "key": os.environ["PIXABAY_API_KEY"].strip(),
        "q": termo[:100],
        "safesearch": "true",
        "per_page": 50,
    }
    r = requests.get(API, params=params, timeout=30)
    r.raise_for_status()
    palavras = termo.lower().split()
    minimo = 1 if len(palavras) == 1 else 2  # pelo menos 2 palavras do termo nas tags
    lista = []
    for h in r.json().get("hits", []):
        f = melhor_arquivo(h)
        nota = pontuar(h, palavras)
        if f and h.get("duration", 0) >= 6 and nota >= minimo:
            vertical = f["height"] > f["width"]
            lista.append((nota, vertical, h, f))
    # Mais tags batendo primeiro; empate: vertical primeiro
    lista.sort(key=lambda c: (c[0], c[1]), reverse=True)
    return lista


def buscar(termos, saida):
    termos = [t.strip() for t in termos.split("|") if t.strip()]
    for termo in termos:
        lista = candidatos(termo)
        if lista:
            break
        print(f"Nada relevante para '{termo}', tentando o próximo termo")
    else:
        raise SystemExit(f"Nenhum vídeo relevante encontrado para {termos}")

    nota, _, hit, arq = random.choice(lista[:3])
    with requests.get(arq["url"], stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(saida, "wb") as f:
            for bloco in resp.iter_content(1 << 20):
                f.write(bloco)
    print(f"Fundo ('{termo}', {nota} tags batendo): {hit['pageURL']} ({arq['width']}x{arq['height']}) tags: {hit.get('tags')}")


if __name__ == "__main__":
    buscar(sys.argv[1], sys.argv[2])
