#!/usr/bin/env python3
"""Reddit con l'API ufficiale: i post che stanno correndo nelle ultime ore (dal 15/12/2026, per il radar e la ricerca).

Uso:  python3 strumenti/reddit.py [ore] [voti minimi] [subreddit ...]
      di serie: ultime 12 ore, almeno 300 voti, r/singularity r/OpenAI r/ChatGPT r/artificial r/technology
      r/nottheonion r/interestingasfuck r/Damnthatsinteresting

Servono le chiavi di un'app Reddit del proprietario, nelle variabili d'ambiente dell'ambiente cloud:
  REDDIT_CLIENT_ID e REDDIT_CLIENT_SECRET (app di tipo "script", https://www.reddit.com/prefs/apps)
Senza chiavi il programma lo dice e finisce senza errori: la routine va avanti con le altre fonti.

Usa l'accesso "solo applicazione" (nessun utente, nessuna password): legge, non scrive mai.
Per ogni post: voti, commenti, età, voti all'ora, titolo, link esterno (spesso un post di X: poi
strumenti/numeri-x.py dà i numeri dell'originale) e link alla discussione. Ordinati per voti all'ora.
Reddit è un segnale (fonti.md, livello 3): serve a trovare le notizie, non a confermarle.
"""
import base64
import json
import os
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

signal.signal(signal.SIGPIPE, signal.SIG_DFL)
ROMA = ZoneInfo("Europe/Rome")
AGENTE = os.environ.get("REDDIT_USER_AGENT", "linux:scopri-ai-radar:1.0 (lettura notizie, solo lettura)")
PREDEFINITI = ["singularity", "OpenAI", "ChatGPT", "artificial", "technology", "nottheonion",
               "interestingasfuck", "Damnthatsinteresting"]


def gettone(cliente, segreto):
    credenziali = base64.b64encode(f"{cliente}:{segreto}".encode()).decode()
    richiesta = urllib.request.Request(
        "https://www.reddit.com/api/v1/access_token",
        data=urllib.parse.urlencode({"grant_type": "client_credentials"}).encode(),
        headers={"Authorization": f"Basic {credenziali}", "User-Agent": AGENTE})
    with urllib.request.urlopen(richiesta, timeout=30) as risposta:
        return json.load(risposta)["access_token"]


def elenco(token, sub, tipo):
    parametri = "t=day&limit=100" if tipo == "top" else "limit=100"
    richiesta = urllib.request.Request(f"https://oauth.reddit.com/r/{sub}/{tipo}?{parametri}",
                                       headers={"Authorization": f"Bearer {token}", "User-Agent": AGENTE})
    with urllib.request.urlopen(richiesta, timeout=30) as risposta:
        return [figlio["data"] for figlio in json.load(risposta)["data"]["children"]]


def main():
    argomenti = sys.argv[1:]
    ore = int(argomenti.pop(0)) if argomenti and argomenti[0].isdigit() else 12
    minimo = int(argomenti.pop(0)) if argomenti and argomenti[0].isdigit() else 300
    subs = [s.removeprefix("r/") for s in argomenti] or PREDEFINITI
    cliente, segreto = os.environ.get("REDDIT_CLIENT_ID"), os.environ.get("REDDIT_CLIENT_SECRET")
    if not (cliente and segreto):
        print("Reddit saltato: mancano REDDIT_CLIENT_ID e REDDIT_CLIENT_SECRET (vedi la cima di strumenti/reddit.py).")
        return
    try:
        token = gettone(cliente, segreto)
    except urllib.error.HTTPError as errore:
        print(f"Reddit saltato: le chiavi non funzionano ({errore.code} {errore.reason}).")
        return
    except Exception as errore:
        print(f"Reddit saltato: non riesco a collegarmi ({errore}). Controlla che la rete dell'ambiente permetta reddit.com.")
        return
    adesso, visti, post = time.time(), set(), []
    for sub in subs:
        for tipo in ("top", "rising", "hot"):
            try:
                for p in elenco(token, sub, tipo):
                    if p["id"] in visti or adesso - p["created_utc"] > ore * 3600 or p.get("score", 0) < minimo:
                        continue
                    visti.add(p["id"])
                    post.append(p)
            except Exception as errore:
                print(f"r/{sub} ({tipo}): non letto ({errore})")
            time.sleep(0.7)  # gentile con i limiti di Reddit
    for p in post:
        p["_ore"] = max((adesso - p["created_utc"]) / 3600, 0.1)
        p["_velocita"] = p["score"] / p["_ore"]
    post.sort(key=lambda p: p["_velocita"], reverse=True)
    print(f"Reddit, ultime {ore} ore, almeno {minimo} voti, {len(subs)} subreddit: {len(post)} post (i più veloci prima)")
    for p in post:
        quando = datetime.fromtimestamp(p["created_utc"], ROMA).strftime("%d/%m %H:%M")
        esterno = p.get("url_overridden_by_dest") or ""
        discussione = f"https://www.reddit.com{p['permalink']}"
        link = f"{esterno} — {discussione}" if esterno and esterno != discussione else discussione
        video = " [video]" if p.get("is_video") or "v.redd.it" in esterno else ""
        print(f"- r/{p['subreddit']}: {p['score']} voti ({int(p['_velocita'])} all'ora), {p.get('num_comments', 0)} commenti, "
              f"{quando} ({str(round(p['_ore'], 1)).replace('.', ',')} ore fa){video} — {p['title']} — {link}")


if __name__ == "__main__":
    main()
