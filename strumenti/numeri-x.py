#!/usr/bin/env python3
"""I numeri di un post di X: quanto è fresco e quanto sta correndo (dal 15/12/2026, per il radar).

Uso:  python3 strumenti/numeri-x.py https://x.com/<account>/status/<id> [altri link...]

Legge api.fxtwitter.com, lo stesso servizio con cui prendiamo gli MP4 dei video (CLAUDE.md): niente login, niente chiavi.
X da qui non si cerca: questo programma serve quando il link c'è già (da Reddit, Hacker News, una testata, il proprietario).
Per ogni post: autore e follower, ora italiana, età, visualizzazioni, like, repost, visualizzazioni all'ora,
se cita un altro post (allora l'originale è quello), se c'è una nota della comunità, e il link MP4 del video.
"""
import json
import re
import signal
import sys
import time
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

signal.signal(signal.SIGPIPE, signal.SIG_DFL)
ROMA = ZoneInfo("Europe/Rome")


def leggi(account, numero):
    richiesta = urllib.request.Request(f"https://api.fxtwitter.com/{account}/status/{numero}",
                                       headers={"User-Agent": "scopri-ai-radar/1.0"})
    with urllib.request.urlopen(richiesta, timeout=30) as risposta:
        return json.load(risposta).get("tweet") or {}


def numero_leggibile(n):
    if n is None:
        return "?"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mln".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.1f} mila".replace(".", ",")
    return str(n)


def descrivi(t):
    autore = t.get("author") or {}
    creato = t.get("created_timestamp") or 0
    ore = max((time.time() - creato) / 3600, 0.1)
    viste = t.get("views")
    righe = [
        f"@{autore.get('screen_name')} ({autore.get('name')}, {numero_leggibile(autore.get('followers'))} follower)"
        f" — {datetime.fromtimestamp(creato, ROMA).strftime('%d/%m %H:%M')} ora italiana, {str(round(ore, 1)).replace('.', ',')} ore fa",
        f"  {numero_leggibile(viste)} visualizzazioni · {numero_leggibile(t.get('likes'))} like · "
        f"{numero_leggibile(t.get('retweets'))} repost · {numero_leggibile(t.get('replies'))} risposte"
        + (f" · {numero_leggibile(int(viste / ore))} visualizzazioni all'ora" if viste else ""),
        f"  Testo: {(t.get('text') or '').strip()[:280]}",
    ]
    for video in (t.get("media") or {}).get("videos") or []:
        righe.append(f"  Video {video.get('width')}×{video.get('height')}, {video.get('duration')} s: {video.get('url')}")
    if t.get("quote"):
        q = t["quote"]
        righe.append(f"  Cita un altro post (l'originale potrebbe essere quello): {q.get('url')}")
    if t.get("community_note"):
        nota = t["community_note"]
        testo = nota.get("text") if isinstance(nota, dict) else nota
        righe.append(f"  Nota della comunità: {str(testo)[:300]}")
    return "\n".join(righe)


def main():
    link = sys.argv[1:]
    if not link:
        sys.exit(__doc__)
    for url in link:
        m = re.search(r"(?:x|twitter|fxtwitter|vxtwitter)\.com/([^/]+)/status/(\d+)", url)
        if not m:
            print(f"Non è un link a un post di X: {url}")
            continue
        try:
            print(f"{url}\n{descrivi(leggi(m.group(1), m.group(2)))}\n")
        except Exception as errore:  # un link rotto non ferma gli altri
            print(f"{url}\n  Non riesco a leggerlo: {errore}\n")


if __name__ == "__main__":
    main()
