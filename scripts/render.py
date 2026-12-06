"""Monta o Reel: vídeo de fundo escurecido + texto do stack por cima.

Uso: python scripts/render.py <fundo.mp4> <tema.json> <saida.mp4>
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_BOLD = str(ROOT / "fonts" / "Poppins-Bold.ttf")
FONT_MED = str(ROOT / "fonts" / "Poppins-Medium.ttf")

W, H = 1080, 1920
DURACAO = 15
AMARELO = (245, 197, 66)
BRANCO = (255, 255, 255)
CINZA = (225, 225, 225)
MARGEM = 100


def fonte(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def largura(draw, txt, f):
    return draw.textbbox((0, 0), txt, font=f)[2]


def quebrar(draw, txt, f, max_w):
    palavras, linhas, atual = txt.split(), [], ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if largura(draw, teste, f) <= max_w:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def texto_sombra(draw, xy, txt, f, cor):
    x, y = xy
    draw.text((x + 3, y + 3), txt, font=f, fill=(0, 0, 0, 200))
    draw.text((x, y), txt, font=f, fill=cor)


def gerar_overlays(tema, pasta):
    """Gera 1 PNG por item (aparecem um a um) + o título."""
    itens = tema["itens"]
    f_tit = fonte(FONT_BOLD, 56)
    f_nome = fonte(FONT_BOLD, 50)
    f_dose = fonte(FONT_BOLD, 42)
    f_nota = fonte(FONT_MED, 32)
    util = W - 2 * MARGEM

    # Calcula altura total para centralizar o bloco na tela
    tmp = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    tit_linhas = quebrar(tmp, tema["titulo"].upper(), f_tit, util + 60)
    bloco_h = len(tit_linhas) * 72 + 50
    alturas = []
    for it in itens:
        n = quebrar(tmp, it["nota"], f_nota, util + 40)
        h = 70 + len(n) * 44 + 48
        alturas.append(h)
        bloco_h += h
    y0 = max(180, (H - bloco_h) // 2)

    camadas = []
    # Título
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = y0
    for linha in tit_linhas:
        x = (W - largura(d, linha, f_tit)) // 2
        texto_sombra(d, (x, y), linha, f_tit, BRANCO)
        y += 72
    y += 50
    p = pasta / "camada_0.png"
    img.save(p)
    camadas.append(p)

    # Itens
    for i, it in enumerate(itens, start=1):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # Diminui a fonte do nome até caber ao lado da dose
        dw = largura(d, it["dose"], f_dose)
        tam = 50
        f_n = fonte(FONT_BOLD, tam)
        while tam > 34 and largura(d, it["nome"], f_n) + dw + 30 > util:
            tam -= 2
            f_n = fonte(FONT_BOLD, tam)
        texto_sombra(d, (MARGEM, y + (50 - tam)), it["nome"], f_n, BRANCO)
        texto_sombra(d, (W - MARGEM - dw, y + 8), it["dose"], f_dose, AMARELO)
        yy = y + 70
        for linha in quebrar(d, it["nota"], f_nota, util + 40):
            x = (W - largura(d, linha, f_nota)) // 2
            texto_sombra(d, (x, yy), linha, f_nota, CINZA)
            yy += 44
        y += alturas[i - 1]
        p = pasta / f"camada_{i}.png"
        img.save(p)
        camadas.append(p)
    return camadas


def render(fundo, tema_path, saida):
    tema = json.loads(Path(tema_path).read_text(encoding="utf-8"))
    pasta = Path(saida).parent / "tmp_camadas"
    pasta.mkdir(parents=True, exist_ok=True)
    camadas = gerar_overlays(tema, pasta)

    # Título em 0.2s; itens entram em sequência até ~4s, depois tudo fica parado para leitura
    inicio = [0.2] + [0.8 + 0.5 * i for i in range(len(camadas) - 1)]

    entradas = ["-stream_loop", "-1", "-i", str(fundo)]
    for c in camadas:
        entradas += ["-loop", "1", "-t", str(DURACAO), "-i", str(c)]

    filtros = [
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"fps=30,eq=saturation=1.15:contrast=1.05,"
        f"drawbox=0:0:{W}:{H}:color=black@0.4:t=fill[bg]"
    ]
    atual = "bg"
    for i, t in enumerate(inicio, start=1):
        filtros.append(f"[{i}:v]format=rgba,fade=in:st={t}:d=0.4:alpha=1[c{i}]")
        filtros.append(f"[{atual}][c{i}]overlay=0:0[v{i}]")
        atual = f"v{i}"

    # Música do humor do tema (musicas/<humor>/); sem pasta do humor, qualquer uma de musicas/
    musicas = sorted((ROOT / "musicas" / tema.get("musica", "")).glob("*.mp3")) or sorted((ROOT / "musicas").rglob("*.mp3"))
    idx_audio = len(camadas) + 1
    if musicas:
        import random
        entradas += ["-i", str(random.choice(musicas))]
        filtros.append(f"[{idx_audio}:a]afade=t=out:st={DURACAO - 1.5}:d=1.5[a]")
    else:
        entradas += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        filtros.append(f"[{idx_audio}:a]anull[a]")

    cmd = [
        "ffmpeg", "-y", *entradas,
        "-filter_complex", ";".join(filtros),
        "-map", f"[{atual}]", "-map", "[a]", "-t", str(DURACAO),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(saida),
    ]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    render(*sys.argv[1:4])
