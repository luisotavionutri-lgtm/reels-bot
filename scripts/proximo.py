"""Pega o próximo tema da fila, gera tema.json, legenda.txt e termo.txt e avança o contador.

Uso: python scripts/proximo.py <pasta_saida>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(saida):
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    temas = json.loads((ROOT / "temas.json").read_text(encoding="utf-8"))
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    estado_p = ROOT / "estado.json"
    estado = json.loads(estado_p.read_text()) if estado_p.exists() else {"indice": 0}

    i = estado["indice"]
    if i >= len(temas):
        raise SystemExit("Fila de temas acabou. Adicione mais temas em temas.json.")
    tema = temas[i]

    (saida / "tema.json").write_text(json.dumps(tema, ensure_ascii=False), encoding="utf-8")
    (saida / "termo.txt").write_text(tema["busca_video"], encoding="utf-8")
    legenda = tema["legenda"].strip() + "\n\n" + "\n\n".join(config["rodape_legenda"])
    (saida / "legenda.txt").write_text(legenda, encoding="utf-8")

    estado["indice"] = i + 1
    estado_p.write_text(json.dumps(estado))
    print(f"Tema {i + 1}/{len(temas)}: {tema['titulo']}")


if __name__ == "__main__":
    main(sys.argv[1])
