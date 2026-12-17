#!/usr/bin/env python3
"""Immagini fatte sul Mac del proprietario con Draw Things (FLUX.3 [klein]), dal 15/12/2026.

Le routine nel cloud non possono far girare Draw Things: lasciano la richiesta su GitHub, la "fabbrica"
sul Mac (strumenti/mac/immagini-mac.sh) la vede entro un minuto, genera l'immagine e la rimette su GitHub.
Istruzioni complete (quando usarle, come scrivere il prompt, il giro valuta-migliora): routine/immagini-mac.md

Uso, dalla cartella del repository:
  python3 strumenti/immagine.py genera --nome <slug>-<cosa> --prompt-file prompt.txt \\
          [--formato verticale|post|quadrato|orizzontale|storia] [--varianti 2] [--seed N] \\
          [--base immagini/uscite/<id>.jpg | foto.jpg] [--forza 1.0] [--cartella carousels/<slug>/media]
  python3 strumenti/immagine.py chiedi  ...stessi argomenti...   (solo la richiesta: stampa gli id e torna subito)
  python3 strumenti/immagine.py attendi <id> [<id> ...] [--cartella ...] [--max 540]
  python3 strumenti/immagine.py stato
  python3 strumenti/immagine.py controlla --prompt-file prompt.txt [--modifica]   (controlla senza mandare)

Con --base l'immagine non nasce da zero: il prompt diventa un'istruzione di modifica
("Replace …, keep … exactly the same").

Il prompt si controlla prima di mandarlo (regole ufficiali di Black Forest Labs, routine/immagini-mac.md):
in inglese, almeno 100 parole (30 per una modifica), niente frasi in negativo ("no text") e niente lodi
("masterpiece", "8k"); una modifica chiude dicendo cosa resta uguale. Se non va, la richiesta non parte.
--prompt-del-post salta il controllo della lunghezza: solo per mostrare cosa fa un prompt pubblicato così com'è.

Esiti (codice di uscita):
  0  tutte pronte, scaricate nella --cartella (JPG + JSON con prompt e seme)
  3  il Mac ci sta ancora lavorando: rilancia «attendi» con gli stessi id
  2  il Mac non risponde (spento, addormentato, senza rete): vai avanti senza e dillo al proprietario
  1  errore: il motivo è scritto (per esempio Draw Things non installato o richiesta sbagliata)

Non tocca il lavoro in corso nella cartella del repository: le richieste si salvano da una cartella
temporanea presa dall'ultima versione di GitHub (git worktree), e le immagini si leggono da origin/main.
"""
import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FORMATI = {  # larghezza × altezza, multipli di 64 (Draw Things li vuole così)
    "verticale": (768, 1024),     # 3:4, va bene nei riquadri delle slide
    "post": (1024, 1280),         # 4:5, come le slide (1080×1350)
    "quadrato": (1024, 1024),
    "orizzontale": (1024, 768),
    "storia": (768, 1344),        # quasi 9:16: si taglia un po' ai lati
}
SOGLIA_PRESA = int(os.environ.get("SCOPRI_IMMAGINI_SOGLIA", "240"))     # dopo 4 minuti senza presa in carico: Mac spento
SOGLIA_FERMO = int(os.environ.get("SCOPRI_IMMAGINI_FERMO", "1500"))     # dopo 25 minuti in lavorazione: Mac fermo
OGNI = int(os.environ.get("SCOPRI_IMMAGINI_OGNI", "15"))                # secondi tra un controllo e l'altro
ROMA = ZoneInfo("Europe/Rome")


def git(*args, cwd=None, check=True, binario=False):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=not binario)
    if check and r.returncode != 0:
        err = r.stderr if not binario else r.stderr.decode(errors="replace")
        raise RuntimeError(f"git {' '.join(args)}: {err.strip()}")
    return r


def radice():
    r = git("rev-parse", "--show-toplevel", cwd=Path(__file__).resolve().parent, check=False)
    if r.returncode != 0:
        sys.exit("Non trovo il repository: lancia lo strumento da dentro scopri__ai")
    return Path(r.stdout.strip())


def aggiorna(repo):
    for prova in range(4):
        if git("fetch", "-q", "origin", "main", cwd=repo, check=False).returncode == 0:
            return True
        time.sleep(3 * (prova + 1))
    return False


def su_github(repo, percorso):
    return git("cat-file", "-e", f"origin/main:{percorso}", cwd=repo, check=False).returncode == 0


def leggi(repo, percorso, binario=False):
    r = git("show", f"origin/main:{percorso}", cwd=repo, check=False, binario=binario)
    return r.stdout if r.returncode == 0 else None


def elenco(repo, cartella):
    r = git("ls-tree", "--name-only", "origin/main", f"{cartella}/", cwd=repo, check=False)
    return [Path(x).name for x in r.stdout.split()] if r.returncode == 0 else []


PAROLE_IT = ("il", "lo", "gli", "della", "delle", "dello", "dei", "con", "per", "che", "una", "uno",
             "sono", "nel", "nella", "sul", "sulla", "del", "di", "come", "molto")
PAROLE_EN = ("the", "of", "with", "on", "in", "and", "is", "at", "from", "by", "to", "its", "into", "over")
NEGAZIONI = re.compile(r"\b(no|without|not|never|avoid(?:ing)?)\s+(any\s+)?(text|texts|lettering|letters?|words?|"
                       r"logos?|watermarks?|captions?|labels?|people|persons?|humans?|blur|signs?|writing)\b", re.I)
LODI = re.compile(r"\b(masterpiece|best quality|high quality|highly detailed|ultra[- ]?detailed|hyper[- ]?realistic|"
                  r"[48]k|award[- ]winning|trending on \w+|stunning|breathtaking|beautiful|gorgeous|amazing)\b", re.I)


def controlla_prompt(prompt, modifica, del_post=False):
    """Restituisce l'elenco dei problemi (vuoto = va bene). Regole: routine/immagini-mac.md"""
    problemi = []
    parole = re.findall(r"[A-Za-zÀ-ÿ'’-]+", prompt)
    minimo = 30 if modifica else 100
    if not del_post and len(parole) < minimo:
        problemi.append(f"troppo corto: {len(parole)} parole, ne servono almeno {minimo}. "
                        "Descrivi mezzo e stile, inquadratura, soggetto con posizione e materiali, luce, colori, sfondo")
    if len(parole) > 400:
        problemi.append(f"troppo lungo: {len(parole)} parole (oltre 350 il modello comincia a ignorare dei pezzi)")
    testo = " " + " ".join(w.lower() for w in parole) + " "
    it = sum(testo.count(f" {w} ") for w in PAROLE_IT)
    en = sum(testo.count(f" {w} ") for w in PAROLE_EN)
    if it > en:
        problemi.append("sembra scritto in italiano: il prompt va in inglese")
    neg = sorted({m.group(0).lower() for m in NEGAZIONI.finditer(prompt)})
    if neg and not del_post:
        problemi.append("frasi in negativo (" + ", ".join(neg) + "): FLUX non le capisce, descrivi cosa c'è "
                        "(es. 'blank unmarked pages', 'an empty street', 'a smooth plain wall')")
    lodi = sorted({m.group(0).lower() for m in LODI.finditer(prompt)})
    if lodi and not del_post:
        problemi.append("parole di lode che il modello ignora (" + ", ".join(lodi) + "): mettici dettagli che si vedono")
    if modifica and not re.search(r"\b(keep|keeping|unchanged|same|preserve|preserving|untouched)\b", prompt, re.I):
        problemi.append("una modifica deve chiudere dicendo cosa resta uguale (es. 'Keep … exactly the same.')")
    return problemi


def pulito(testo):
    testo = re.sub(r"[^a-z0-9-]+", "-", testo.lower()).strip("-")
    return re.sub(r"-{2,}", "-", testo)[:60] or "immagine"


# ---------------------------------------------------------------- chiedi

def chiedi(a):
    repo = radice()
    if a.prompt_file:
        prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
    else:
        prompt = (a.prompt or "").strip()
    if not prompt:
        sys.exit("Serve il prompt (--prompt-file oppure --prompt)")
    problemi = controlla_prompt(prompt, modifica=bool(a.base), del_post=a.prompt_del_post)
    if problemi:
        print("Prompt da sistemare, richiesta NON mandata:")
        for x in problemi:
            print(f"  - {x}")
        print("Regole ed esempi: routine/immagini-mac.md, «Come si scrive il prompt».")
        sys.exit(1)
    # Con --base e senza misure, Draw Things tiene quelle dell'immagine di partenza: se le misure non hanno
    # le stesse proporzioni, la userebbe solo come ispirazione invece di modificarla
    misure = not a.base or a.formato or a.larghezza or a.altezza
    larg, alt = FORMATI[a.formato or "verticale"]
    if a.larghezza or a.altezza:
        larg, alt = a.larghezza or larg, a.altezza or alt
    if misure and (larg % 64 or alt % 64):
        sys.exit("Larghezza e altezza devono essere multipli di 64")
    if not aggiorna(repo):
        sys.exit("GitHub non risponde: richiesta non salvata")
    if su_github(repo, "immagini/SPENTA"):
        print("La fabbrica di immagini è spenta (immagini/SPENTA su GitHub: disinstallata dal Mac).")
        print("Vai avanti senza immagini dal Mac (oggetti 3D o schede di interfaccia).")
        sys.exit(2)

    ora = datetime.now(ROMA)
    base_nome = f"{pulito(a.nome)}-{ora:%H%M%S}"
    ids = [base_nome if a.varianti == 1 else f"{base_nome}-{k + 1}" for k in range(a.varianti)]

    base_repo, base_file = None, None
    if a.base:
        if su_github(repo, a.base):
            base_repo = a.base                       # già su GitHub (es. un'immagine fatta prima dal Mac)
        elif Path(a.base).is_file():
            base_file = Path(a.base).resolve()       # file locale: va caricato insieme alla richiesta
            base_repo = f"immagini/basi/{base_nome}{base_file.suffix.lower() or '.jpg'}"
        else:
            sys.exit(f"Immagine di partenza non trovata: {a.base}")

    richieste = {}
    for k, i in enumerate(ids):
        r = {"id": i, "prompt": prompt}
        if misure:
            r.update({"larghezza": larg, "altezza": alt})
        r.update({"creata": int(time.time()), "creata_alle": ora.isoformat(timespec="seconds")})
        if a.seed is not None:
            r["seed"] = a.seed + k
        if a.passi:
            r["passi"] = a.passi
        if a.diagnosi:
            r["diagnosi"] = True
        if a.modello:
            r["modello"] = a.modello
        if base_repo:
            r["base"] = base_repo
            r["forza"] = a.forza
        richieste[i] = r

    lavoro = Path(tempfile.mkdtemp(prefix="scopri-richiesta-"))
    try:
        for prova in range(5):
            git("worktree", "add", "-q", "--detach", "--force", str(lavoro / "wt"), "origin/main", cwd=repo)
            wt = lavoro / "wt"
            (wt / "immagini/richieste").mkdir(parents=True, exist_ok=True)
            for i, r in richieste.items():
                (wt / f"immagini/richieste/{i}.json").write_text(
                    json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if base_file:
                (wt / base_repo).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(base_file, wt / base_repo)
            git("add", "immagini", cwd=wt)
            chi = [] if git("config", "user.email", cwd=wt, check=False).stdout.strip() else \
                ["-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com"]
            git(*chi, "commit", "-q", "-m", f"Immagini: richiesta {base_nome} ({len(ids)})", cwd=wt)
            if git("push", "-q", "origin", "HEAD:main", cwd=wt, check=False).returncode == 0:
                break
            # qualcuno ha salvato nel frattempo: si riparte dall'ultima versione
            git("worktree", "remove", "--force", str(wt), cwd=repo, check=False)
            time.sleep(3 * (prova + 1))
            aggiorna(repo)
        else:
            sys.exit("Push non riuscito: la richiesta non è arrivata su GitHub")
    finally:
        git("worktree", "remove", "--force", str(lavoro / "wt"), cwd=repo, check=False)
        git("worktree", "prune", cwd=repo, check=False)
        shutil.rmtree(lavoro, ignore_errors=True)
    aggiorna(repo)
    print(f"Richiesta salvata: {len(ids)} immagin{'e' if len(ids) == 1 else 'i'} "
          + (f"{larg}×{alt}" if misure else "con le misure dell'originale")
          + (f", modifica di {base_repo}" if base_repo else ""))
    for i in ids:
        print(f"ID {i}")
    return ids


# ---------------------------------------------------------------- attendi

def attendi(ids, cartella, massimo):
    repo = radice()
    cartella = Path(cartella)
    cartella.mkdir(parents=True, exist_ok=True)
    fatti, errori, fermi = {}, {}, set()
    inizio = time.time()
    ultimo_stato = ""
    while True:
        fermi = set()
        if not aggiorna(repo):
            print("GitHub non risponde, riprovo…", flush=True)
        in_corso = elenco(repo, "immagini/in-corso")
        attesa = []
        for i in ids:
            if i in fatti or i in errori:
                continue
            if su_github(repo, f"immagini/uscite/{i}.jpg"):
                (cartella / f"{i}.jpg").write_bytes(leggi(repo, f"immagini/uscite/{i}.jpg", binario=True))
                dettagli = leggi(repo, f"immagini/uscite/{i}.json") or "{}"
                (cartella / f"{i}.json").write_text(dettagli, encoding="utf-8")
                d = json.loads(dettagli)
                fatti[i] = cartella / f"{i}.jpg"
                print(f"✓ {i}: {fatti[i]} (seme {d.get('seed')}, {d.get('secondi')} s)", flush=True)
                continue
            motivo = leggi(repo, f"immagini/uscite/{i}.errore.txt")
            if motivo is not None:
                errori[i] = motivo.strip()
                print(f"✗ {i}: {errori[i]}", flush=True)
                continue
            dove = "in-corso" if f"{i}.json" in in_corso else "richieste"
            r = json.loads(leggi(repo, f"immagini/{dove}/{i}.json") or "{}")
            eta = time.time() - r.get("creata", time.time())
            if dove == "richieste" and not in_corso and eta > SOGLIA_PRESA:
                fermi.add(i)          # nessuno l'ha presa e il Mac non sta lavorando ad altro
            elif dove == "in-corso" and eta > SOGLIA_FERMO:
                fermi.add(i)          # presa ma mai finita: il Mac si è fermato a metà
            elif not r:
                errori[i] = "richiesta non trovata su GitHub"
            else:
                attesa.append(f"{i} ({'in lavorazione' if dove == 'in-corso' else 'in coda'})")
        attesa = [x for x in attesa if x.split(" ")[0] not in fermi]
        if not attesa:
            break
        stato = ", ".join(attesa)
        if stato != ultimo_stato:
            print(f"… {stato}", flush=True)
            ultimo_stato = stato
        if time.time() - inizio > massimo:
            print("Il Mac ci sta ancora lavorando: rilancia «attendi» con gli stessi id.")
            return 3
        time.sleep(OGNI)

    if fermi:
        print("Il Mac non risponde (spento, addormentato o senza rete) per: " + ", ".join(sorted(fermi)))
        print("Vai avanti senza queste immagini e scrivilo al proprietario.")
    if errori:
        return 1
    return 2 if fermi else 0


# ---------------------------------------------------------------- stato

def stato(_a):
    repo = radice()
    if not aggiorna(repo):
        sys.exit("GitHub non risponde")
    for cartella, titolo in (("immagini/richieste", "In coda"), ("immagini/in-corso", "In lavorazione sul Mac")):
        voci = [x[:-5] for x in elenco(repo, cartella) if x.endswith(".json")]
        print(f"{titolo}: {', '.join(voci) if voci else 'niente'}")
    uscite = sorted(x for x in elenco(repo, "immagini/uscite") if x.endswith(".json"))
    print("Ultime fatte: " + (", ".join(x[:-5] for x in uscite[-5:]) if uscite else "nessuna"))


def main():
    p = argparse.ArgumentParser(description="Immagini dal Mac con Draw Things (routine/immagini-mac.md)")
    sub = p.add_subparsers(dest="comando", required=True)

    def argomenti_richiesta(s):
        s.add_argument("--nome", required=True, help="di solito <slug>-<cosa>, es. 2026-12-18-prompt-ufficio-copertina")
        s.add_argument("--prompt-file")
        s.add_argument("--prompt")
        s.add_argument("--formato", choices=FORMATI, help="predefinito: verticale; con --base, le misure dell'originale")
        s.add_argument("--larghezza", type=int)
        s.add_argument("--altezza", type=int)
        s.add_argument("--varianti", type=int, default=1, choices=range(1, 5), metavar="1-4")
        s.add_argument("--seed", type=int)
        s.add_argument("--passi", type=int, help="lascia vuoto: valgono quelli consigliati dal modello (16)")
        s.add_argument("--base", help="immagine da modificare: percorso su GitHub o file locale")
        s.add_argument("--forza", type=float, default=1.0, help="con --base: 1.0 per i modelli di modifica")
        s.add_argument("--diagnosi", action="store_true",
                       help="il Mac rimanda anche versione del programma, modelli e diario (per capire un problema)")
        s.add_argument("--modello", help="un altro modello già scaricato sul Mac, solo per prove (es. flux_3_klein_q8p.ckpt)")
        s.add_argument("--prompt-del-post", action="store_true",
                       help="rubrica prompt: manda il prompt pubblicato così com'è (salta il controllo della lunghezza)")

    s = sub.add_parser("chiedi"); argomenti_richiesta(s)
    s = sub.add_parser("genera"); argomenti_richiesta(s)
    s.add_argument("--cartella", default="immagini/scaricate")
    s.add_argument("--max", type=int, default=540, help="secondi di attesa (resta sotto i 10 minuti di un comando)")
    s = sub.add_parser("attendi")
    s.add_argument("ids", nargs="+")
    s.add_argument("--cartella", default="immagini/scaricate")
    s.add_argument("--max", type=int, default=540)
    sub.add_parser("stato")
    s = sub.add_parser("controlla", help="controlla un prompt senza mandarlo")
    s.add_argument("--prompt-file")
    s.add_argument("--prompt")
    s.add_argument("--modifica", action="store_true", help="è un'istruzione di modifica (con --base)")

    a = p.parse_args()
    if a.comando == "chiedi":
        chiedi(a)
    elif a.comando == "genera":
        ids = chiedi(a)
        sys.exit(attendi(ids, a.cartella, a.max))
    elif a.comando == "attendi":
        sys.exit(attendi(a.ids, a.cartella, a.max))
    elif a.comando == "controlla":
        testo = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else (a.prompt or "")
        problemi = controlla_prompt(testo.strip(), modifica=a.modifica)
        n = len(re.findall(r"[A-Za-zÀ-ÿ'’-]+", testo))
        print(f"{n} parole: " + ("va bene" if not problemi else "da sistemare"))
        for x in problemi:
            print(f"  - {x}")
        sys.exit(1 if problemi else 0)
    else:
        stato(a)


if __name__ == "__main__":
    main()
