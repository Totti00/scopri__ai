#!/usr/bin/env python3
"""Hacker News: le storie più votate delle ultime ore, una per riga (dal 10/12/2026).

Uso:  python3 strumenti/hacker-news.py [ore] [punti minimi]
      di serie: ultime 48 ore, almeno 100 punti

Legge l'API pubblica di Hacker News su hn.algolia.com (niente login).
Per ogni storia: punti, commenti, ora italiana, titolo, link alla notizia e link alla discussione.
Hacker News è un segnale (fonti.md, livello 3): serve a trovare le notizie, non a confermarle.
"""
import json
import signal
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # niente errori se l'uscita va in "| head"
ore =int(sys.argv[1]) if len(sys.argv) > 1 else 48
punti = int(sys.argv[2]) if len(sys.argv) > 2 else 100

parametri = urllib.parse.urlencode({
    "tags": "story",
    "numericFilters": f"points>{punti},created_at_i>{int(time.time()) - ore * 3600}",
    "hitsPerPage": 300,
})
with urllib.request.urlopen(f"https://hn.algolia.com/api/v1/search?{parametri}", timeout=30) as risposta:
    storie = json.load(risposta)["hits"]
storie.sort(key=lambda s: s.get("points") or 0, reverse=True)

roma = ZoneInfo("Europe/Rome")
print(f"Hacker News, ultime {ore} ore, almeno {punti} punti: {len(storie)} storie")
for s in storie:
    quando = datetime.fromtimestamp(s["created_at_i"], roma).strftime("%d/%m %H:%M")
    discussione = f"https://news.ycombinator.com/item?id={s['objectID']}"
    link = f"{s['url']} — {discussione}" if s.get("url") else discussione
    print(f"- {s.get('points')} punti, {s.get('num_comments') or 0} commenti, {quando} — {s.get('title')} — {link}")
