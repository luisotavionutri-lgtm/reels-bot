"""Pega o Reel do dia em calendario.json (sem ele, o próximo da fila), gera tema.json, legenda.txt e termo.txt e avança o contador.

Uso: python scripts/proximo.py <pasta_saida>
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent


def escolher(temas, calendario, estado, agora):
    # O 1º Reel roda até 13h30 de Brasília; o 2º, só depois das 15h
    vaga = "reel_curto_13h30" if agora.hour < 14 else "reel_curto_18h30"
    titulo = (calendario.get(agora.strftime("%Y-%m-%d")) or {}).get(vaga)
    por_titulo = {t["titulo"]: t for t in temas}
    if titulo in por_titulo:
        return por_titulo[titulo]
    # Sem Reel no calendário: primeiro tema que nunca saiu nem está reservado
    fora = set(estado["usados"]) | {d.get(v) for d in calendario.values() for v in ("reel_curto_13h30", "reel_curto_18h30")}
    for t in temas:
        if t["titulo"] not in fora:
            return t
    raise SystemExit("Sem Reel para hoje. Preencha calendario.json e temas.json.")


def main(saida):
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    temas = json.loads((ROOT / "temas.json").read_text(encoding="utf-8"))
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    estado_p = ROOT / "estado.json"
    estado = json.loads(estado_p.read_text(encoding="utf-8")) if estado_p.exists() else {"usados": []}

    calendario = json.loads((ROOT / "calendario.json").read_text(encoding="utf-8"))
    tema = escolher(temas, calendario, estado, datetime.now(ZoneInfo("America/Sao_Paulo")))

    (saida / "tema.json").write_text(json.dumps(tema, ensure_ascii=False), encoding="utf-8")
    (saida / "termo.txt").write_text(tema["busca_video"], encoding="utf-8")
    legenda = tema["legenda"].strip() + "\n\n" + "\n\n".join(config["rodape_legenda"])
    (saida / "legenda.txt").write_text(legenda, encoding="utf-8")

    estado["usados"] = [t for t in estado["usados"] if t != tema["titulo"]] + [tema["titulo"]]
    estado_p.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    print(f"Tema do dia: {tema['titulo']}")


if __name__ == "__main__":
    main(sys.argv[1])
