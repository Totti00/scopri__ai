"""Rifà il Reel motion graphics di Freefall (stile tweet A + animazione nella finestra 16:9).
Uso (dalla radice del repository):
    python3 carousels/2026-12-16-news-freefall/motion/build.py            → reel-motion.mp4, anteprima, fotogrammi
    python3 carousels/2026-12-16-news-freefall/motion/build.py --solo-montaggio → riusa motion/finestra.mp4 (se hai cambiato solo tweet.json)
    python3 carousels/2026-12-16-news-freefall/motion/build.py --prova 0,4,8   → solo PNG della finestra in motion/prova-*.png
Testi dell'animazione: motion.template.html. Testo sopra il video: chiave "reel" di ../tweet.json.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

QUI = pathlib.Path(__file__).resolve().parent
CARTELLA = QUI.parent
RADICE = CARTELLA.parent.parent
sys.path.insert(0, str(RADICE / "strumenti"))
import tweet  # noqa: E402  (stessa cornice di strumenti/tweet.py)

GIF = CARTELLA / "media/freefall-walid.mp4"
FPS, FPS_GIF = 30, 15
FIN_Y, FIN_H = 690, 608      # finestra 16:9 dello stile tweet: così sotto c'è posto per «🔔 Segui Scopri AI»


def esegui(cmd):
    subprocess.run(cmd, check=True)


def svg(nome, colore):
    s = (QUI / "assets" / f"{nome}.svg").read_text()
    return s.replace("<svg ", f'<svg fill="{colore}" ', 1).replace("<title>", "<title hidden>")


def prepara():
    cartella_gif = QUI / "gif"
    if cartella_gif.exists():
        shutil.rmtree(cartella_gif)
    cartella_gif.mkdir()
    esegui(["ffmpeg", "-y", "-v", "error", "-i", str(GIF), "-vf", f"fps={FPS_GIF},scale=576:576:flags=lanczos",
            str(cartella_gif / "%03d.png")])
    fot = sorted(cartella_gif.glob("*.png"))
    pagina = (QUI / "motion.template.html").read_text()
    for k, v in {"{{OPENAI_BIANCO}}": svg("openai", "#ffffff"), "{{CLAUDE}}": svg("claude", "#D97757"),
                 "{{GEMINI}}": svg("gemini", "#8FA3FF"), "{{APPLE}}": svg("apple", "#ffffff"),
                 "{{N_GIF}}": str(len(fot)), "{{FPS_GIF}}": str(FPS_GIF),
                 "{{GIF}}": "".join(f'<img src="gif/{f.name}">' for f in fot)}.items():
        pagina = pagina.replace(k, v)
    (QUI / "motion.html").write_text(pagina, encoding="utf-8")
    return len(fot)


def main():
    n = prepara()
    print(f"GIF: {n} fotogrammi ({n / FPS_GIF:.2f} s)")
    if "--prova" in sys.argv:
        tempi = sys.argv[sys.argv.index("--prova") + 1]
        esegui(["node", str(QUI / "render.cjs"), str(QUI / "motion.html"), str(QUI / "prova.png"), "30", "--solo", tempi])
        return
    finestra = QUI / "finestra.mp4"
    if "--solo-montaggio" not in sys.argv or not finestra.exists():   # --solo-montaggio riusa finestra.mp4 già fatto
        esegui(["node", str(QUI / "render.cjs"), str(QUI / "motion.html"), str(finestra), str(FPS)])
    durata = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(finestra)],
                                  capture_output=True, text=True, check=True).stdout)

    r = json.loads((CARTELLA / "tweet.json").read_text())["reel"]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="motion-"))
    try:
        cornice, fin = tweet.fotografa(tweet.pagina_reel(r, FIN_H), 1080, 1920, tmp, "reel")
        assert fin == {"x": 0, "y": FIN_Y, "w": 1080, "h": FIN_H}, fin
        out = CARTELLA / "reel-motion.mp4"
        esegui(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=1080x1920:r={FPS}", "-i", str(finestra),
                "-loop", "1", "-i", str(cornice), "-filter_complex",
                f"[0:v][1:v]overlay=0:{FIN_Y}:shortest=1[b];[b][2:v]overlay=0:0:shortest=1,format=yuv420p[v]",
                "-map", "[v]", "-an", "-t", f"{durata:.3f}", "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-crf", "18",
                "-preset", "slow", "-movflags", "+faststart", str(out)])
        esegui(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-frames:v", "1", "-update", "1",
                str(CARTELLA / "reel-motion-anteprima.png")])
        tempi = [1.5, 4.4, 7.5, 10.5, 16.8, 19.5]
        ingressi = sum((["-ss", str(t), "-i", str(out)] for t in tempi), [])
        filtro = "".join(f"[{i}:v]scale=360:640,trim=end_frame=1[f{i}];" for i in range(len(tempi)))
        filtro += "".join(f"[f{i}]" for i in range(len(tempi))) + "xstack=inputs=6:layout=0_0|360_0|720_0|1080_0|1440_0|1800_0"
        esegui(["ffmpeg", "-y", "-v", "error", *ingressi, "-filter_complex", filtro, "-frames:v", "1", "-q:v", "3",
                "-update", "1", str(CARTELLA / "reel-motion-fotogrammi.jpg")])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Creati reel-motion.mp4, reel-motion-anteprima.png, reel-motion-fotogrammi.jpg")


if __name__ == "__main__":
    main()
