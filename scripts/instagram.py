"""Publica o Reel no Instagram pela Graph API oficial.

Uso: python scripts/instagram.py <url_publica_do_video> <legenda.txt>
Precisa de IG_USER_ID e IG_ACCESS_TOKEN.
"""
import os
import sys
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"


def publicar(video_url, legenda):
      uid = os.environ["IG_USER_ID"].strip()
    token = os.environ["IG_ACCESS_TOKEN"].strip()

    r = requests.post(f"{GRAPH}/{uid}/media", data={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": legenda,
        "share_to_feed": "true",
        "access_token": token,
    }, timeout=60)
    r.raise_for_status()
    container = r.json()["id"]

    # O Instagram processa o vídeo antes de liberar a publicação
    for _ in range(40):
        s = requests.get(f"{GRAPH}/{container}", params={
            "fields": "status_code,status", "access_token": token}, timeout=30).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            raise SystemExit(f"Instagram recusou o vídeo: {s}")
        time.sleep(15)
    else:
        raise SystemExit("Tempo esgotado esperando o Instagram processar o vídeo")

    r = requests.post(f"{GRAPH}/{uid}/media_publish", data={
        "creation_id": container, "access_token": token}, timeout=60)
    r.raise_for_status()
    print(f"Publicado: media id {r.json()['id']}")


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8") as f:
        publicar(sys.argv[1], f.read())
