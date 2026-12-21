"""Confere calendario.json e temas.json antes do push. Uso: python scripts/validar.py"""
import json
from datetime import date, datetime
from pathlib import Path

from proximo import escolher

ROOT = Path(__file__).resolve().parent.parent
temas = json.loads((ROOT / "temas.json").read_text(encoding="utf-8"))
cal = json.loads((ROOT / "calendario.json").read_text(encoding="utf-8"))
estado = json.loads((ROOT / "estado.json").read_text(encoding="utf-8"))
titulos = [t["titulo"] for t in temas]
assert len(titulos) == len(set(titulos)), "título repetido em temas.json"
for t in temas:
    assert 3 <= len(t["itens"]) <= 5 and all(i["nome"] and i["dose"] and i["nota"] for i in t["itens"]), t["titulo"]
    assert t["legenda"] and t["busca_video"] and (ROOT / "musicas" / t["musica"]).is_dir(), t["titulo"]
reels = []
for d, v in cal.items():
    segunda = date.fromisoformat(d).weekday() == 0
    for k in ("tema", "twitter_8h30", "reel_dados_11h", "reel_curto_13h30", "carrossel_16h", "lofi_21h"):
        assert v[k], f"{d}: falta {k}"
    assert bool(v["reel_curto_18h30"]) != segunda, f"{d}: 18h30 vazio só na segunda"
    for k, h in (("reel_curto_13h30", 12), ("reel_curto_18h30", 16)):
        if v[k]:
            assert v[k] in titulos, f"{d}: '{v[k]}' não existe em temas.json"
            assert escolher(temas, cal, estado, datetime.fromisoformat(f"{d}T{h}:00"))["titulo"] == v[k]
            reels.append(v[k])
assert len(reels) == len(set(reels)), "Reel curto repetido no calendário"
print(f"OK: calendário de {min(cal)} a {max(cal)}, {len(reels)} Reels curtos")
