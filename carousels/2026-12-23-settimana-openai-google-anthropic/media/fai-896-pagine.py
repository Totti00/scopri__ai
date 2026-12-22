"""Rifà media/openai-896-pagine.mp4: parte dalla prima pagina del documento di OpenAI e si allontana finché si vedono tutte e 896.
Serve perché i video in media/ non vanno su GitHub. Uso: python3 media/fai-896-pagine.py   (circa un minuto; servono pdftoppm, ffmpeg, Pillow)
Il PDF è quello pubblicato da OpenAI su GitHub il 19/12/2026 (link qui sotto e in fonti.md)."""
import pathlib
import re
import subprocess
import tempfile
import urllib.request

from PIL import Image

PDF = ("https://raw.githubusercontent.com/openai/math/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-"
       "elliptic-curves-over-Q-December-19-2026/paper.pdf")
USCITA = pathlib.Path(__file__).with_name("openai-896-pagine.mp4")
W, H, FPS, DURATA = 1280, 720, 30, 9.0
PW, PH, G, COLONNE, FONDO = 96, 124, 8, 44, (10, 11, 20)      # miniatura, spazio, pagine per riga


def rendi(tmp, nome, dpi, blocchi):
    """Pagine in PNG, un processo per blocco (da, a)."""
    processi = [subprocess.Popen(["pdftoppm", "-r", str(dpi), "-f", str(a), "-l", str(b), "-png", str(tmp / "p.pdf"), str(tmp / nome)])
                for a, b in blocchi]
    assert not any(p.wait() for p in processi)
    return {int(re.search(r"(\d+)\.png$", f.name).group(1)) - 1: f for f in tmp.glob(nome + "-*.png")}


with tempfile.TemporaryDirectory() as t:
    tmp = pathlib.Path(t)
    urllib.request.urlretrieve(PDF, tmp / "p.pdf")
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(tmp / "p.pdf")], capture_output=True, text=True).stdout).group(1))
    passo = -(-n // 8)
    piccole = rendi(tmp, "s", 26, [(k, min(n, k + passo - 1)) for k in range(1, n + 1, passo)])
    nitide = {divmod(i, COLONNE): Image.open(f).convert("RGB")
              for i, f in rendi(tmp, "g", 90, [(r * COLONNE + 1, r * COLONNE + 9) for r in range(5)]).items()}
    righe = -(-n // COLONNE)
    MW, MH = COLONNE * (PW + G) + G, righe * (PH + G) + G
    muro = Image.new("RGB", (MW, MH), FONDO)
    for i, f in piccole.items():
        r, c = divmod(i, COLONNE)
        muro.paste(Image.open(f).convert("RGB").resize((PW, PH), Image.LANCZOS), (G + c * (PW + G), G + r * (PH + G)))
    piani = [(1.0, muro)]                                      # versioni sempre più piccole, per non sfarfallare da lontano
    while piani[-1][1].width > 2600:
        s, m = piani[-1]
        piani.append((s / 2, m.resize((m.width // 2, m.height // 2), Image.LANCZOS)))

    scala = max(MW / W, MH / H) * 1.02
    fw, fh = W * scala, H * scala                              # inquadratura finale: tutto il muro
    ih = PH * 1.12
    iw = ih * W / H                                            # inquadratura iniziale: la prima pagina
    ix, iy, fx, fy = G + PW / 2 - iw / 2, G + PH / 2 - ih / 2, (MW - fw) / 2, (MH - fh) / 2
    video = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                              str(USCITA)], stdin=subprocess.PIPE)
    for k in range(int(DURATA * FPS)):
        u = min(1, max(0, (k / FPS - 1.4) / 5.4))              # ferma 1,4 s, poi 5,4 s di allontanamento
        w = iw * (fw / iw) ** (u * u * (3 - 2 * u))
        h, q = w * H / W, (w - iw) / (fw - iw)
        x, y = ix + (fx - ix) * q, iy + (fy - iy) * q
        s, sorgente = next(((s, m) for s, m in reversed(piani) if w * s >= W * 0.98), piani[0])
        quadro = sorgente.transform((W, H), Image.EXTENT, (x * s, y * s, (x + w) * s, (y + h) * s), Image.BICUBIC, fillcolor=FONDO)
        larga, alta = PW / w * W, PH / h * H
        if larga > 75:                                         # da vicino: le prime pagine in alta definizione
            for (r, c), im in nitide.items():
                X, Y = (G + c * (PW + G) - x) / w * W, (G + r * (PH + G) - y) / h * H
                if X < W and Y < H and X + larga > 0 and Y + alta > 0:
                    quadro.paste(im.resize((round(larga), round(alta)), Image.LANCZOS), (round(X), round(Y)))
        video.stdin.write(quadro.tobytes())
    video.stdin.close()
    assert video.wait() == 0
print(f"Creato {USCITA.name}: {n} pagine")
