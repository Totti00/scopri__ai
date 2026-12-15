#!/usr/bin/env python3
"""Radar dal Mac: legge X, Reddit o YouTube con Agent-Reach e scrive un pezzo dell'elenco in Markdown (dal 15/12/2026).

Uso (lo lancia strumenti/mac/radar-mac.sh, una fonte per volta, tutte e tre in parallelo):
    uv run --no-project strumenti/mac/leggi.py x       <file di uscita>
    uv run --no-project strumenti/mac/leggi.py reddit  <file di uscita>
    uv run --no-project strumenti/mac/leggi.py youtube <file di uscita>

Le ricerche sono in strumenti/mac/ricerche.txt, divise in [x], [reddit] e [youtube].
Usa solo Agent-Reach («agent-reach <canale> <azione> …»), che legge con i login del proprietario: gira solo sul suo Mac.
Legge e basta: non scrive, non mette like, non pubblica niente.
Funziona con il Python 3.9 del Mac (niente sintassi più nuova).
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROMA = ZoneInfo("Europe/Rome")
QUI = Path(__file__).resolve().parent
AGENTE = os.environ.get("AGENT_REACH", "agent-reach")
STOP = {"NEED_LOGIN", "NEED_SETUP", "NO_AGENT_REACH", "UPSTREAM_BROKEN", "PLATFORM_BLOCKED", "RATE_LIMITED"}
ADESSO = datetime.now(timezone.utc)


def chiedi(*argomenti, attesa=180):
    """Lancia agent-reach e restituisce il suo JSON (ok, items, error)."""
    try:
        r = subprocess.run([AGENTE, *argomenti], capture_output=True, text=True, timeout=attesa)
    except FileNotFoundError:
        return {"ok": False, "error": {"code": "NO_AGENT_REACH", "message": "agent-reach non trovato",
                                       "hint": "Controlla l'installazione (routine/radar-mac.md)."}}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": {"code": "TIMEOUT", "message": f"nessuna risposta in {attesa} s", "hint": ""}}
    testo = r.stdout.strip()
    for prova in (testo, testo.splitlines()[-1] if testo else ""):
        try:
            return json.loads(prova)
        except (json.JSONDecodeError, ValueError):
            pass
    return {"ok": False, "error": {"code": "BAD_OUTPUT", "message": (testo or r.stderr.strip())[-300:], "hint": ""}}


def ricerche(sezione):
    righe, attuale = [], None
    for riga in (QUI / "ricerche.txt").read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if not riga or riga.startswith("#"):
            continue
        if riga.startswith("[") and riga.endswith("]"):
            attuale = riga[1:-1].strip().lower()
        elif attuale == sezione:
            righe.append(riga)
    return righe


def numero(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        return None
    return n


def leggibile(n):
    n = numero(n)
    if n is None:
        return "?"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mln".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.1f} mila".replace(".", ",")
    return str(n)


def quando(valore):
    """Data da quello che danno le piattaforme: «Mon Dec 14 15:33:42 +0000 2026», ISO, secondi, «20261214»."""
    if valore in (None, ""):
        return None
    if isinstance(valore, (int, float)):
        return datetime.fromtimestamp(valore, timezone.utc)
    testo = str(valore).strip()
    if testo.isdigit() and len(testo) == 8:
        return datetime(int(testo[:4]), int(testo[4:6]), int(testo[6:]), tzinfo=timezone.utc)
    if testo.isdigit():
        return datetime.fromtimestamp(int(testo), timezone.utc)
    try:
        return datetime.strptime(testo, "%a %b %d %H:%M:%S %z %Y")
    except ValueError:
        pass
    try:
        d = datetime.fromisoformat(testo.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def ora_italiana(d):
    if not d:
        return "ora ?"
    ore = (ADESSO - d).total_seconds() / 3600
    fa = f"{round(ore, 1)} h fa".replace(".", ",") if ore < 48 else f"{int(ore // 24)} giorni fa"
    return f"{d.astimezone(ROMA).strftime('%d/%m %H:%M')} ({fa})"


def una_riga(testo, quanto=200):
    testo = " ".join(str(testo or "").split())
    return testo if len(testo) <= quanto else testo[:quanto - 1] + "…"


def problema(fonte, cosa, r):
    e = r.get("error") or {}
    consiglio = {"NEED_LOGIN": f"sul Mac: agent-reach login {fonte.lower() if fonte != 'X' else 'twitter'}",
                 "UPSTREAM_BROKEN": "la piattaforma ha bloccato la lettura: si riprova al prossimo giro",
                 "RATE_LIMITED": "troppe richieste: si riprova al prossimo giro"}.get(e.get("code"), e.get("hint") or "")
    return f"- ⚠️ {fonte} ({cosa}): {e.get('code')} — {una_riga(e.get('message'), 160)}" + (f" → {consiglio}" if consiglio else "")


def leggi_x():
    visti, post, guai, domande = set(), [], [], ricerche("x")
    for numero_ricerca, q in enumerate(domande):
        if numero_ricerca:
            time.sleep(15)  # X limita le ricerche: meglio piano
        r = chiedi("twitter", "search", q, "--limit", "20")
        if not r.get("ok"):
            guai.append(problema("X", q, r))
            if (r.get("error") or {}).get("code") in STOP:
                break
            continue
        for it in r.get("items") or []:
            raw = it.get("raw") or {}
            chiave = raw.get("id") or it.get("url")
            if chiave in visti:
                continue
            visti.add(chiave)
            d = quando(raw.get("created_at") or it.get("published_at"))
            ore = max((ADESSO - d).total_seconds() / 3600, 0.1) if d else None
            viste = numero(raw.get("views"))
            post.append({"it": it, "raw": raw, "d": d, "q": q, "viste": viste,
                         "ora": (viste / ore) if (viste and ore) else 0})
    post.sort(key=lambda p: p["ora"], reverse=True)
    righe = [f"## X — {len(domande)} ricerche, {len(post)} post (i più veloci prima)", *guai]
    for p in post[:25]:
        raw, it = p["raw"], p["it"]
        autore = raw.get("author") or it.get("author") or "?"
        link = f"https://x.com/{autore}/status/{raw['id']}" if raw.get("id") else it.get("url")
        righe.append(f"- **{leggibile(p['viste'])}** visualizzazioni (**{leggibile(int(p['ora']))}/ora**) · "
                     f"{leggibile(raw.get('likes'))} like · {ora_italiana(p['d'])} · @{autore} — "
                     f"{una_riga(raw.get('text') or it.get('text'))} — {link}")
        dettagli = []
        video = [u for u in (raw.get("media_urls") or []) if ".mp4" in u]
        if video:
            durata = (raw.get("media_durations") or [0])[0] or 0
            dettagli.append(f"video {round(durata / 1000)} s: {video[0]}")
        citato = raw.get("quoted_tweet")
        if citato:
            dettagli.append(f"cita @{citato.get('author')}, {ora_italiana(quando(citato.get('created_at')))}: "
                            f"{citato.get('url')} — {una_riga(citato.get('text'), 120)}")
        dettagli.append(f"trovato con: {p['q']}")
        righe.extend(f"  - {d}" for d in dettagli)
    return righe


def leggi_reddit():
    post, guai, subs = [], [], ricerche("reddit")
    for sub in subs:
        r = chiedi("reddit", "subreddit", sub, "--limit", "25")
        if not r.get("ok"):
            guai.append(problema("Reddit", f"r/{sub}", r))
            if (r.get("error") or {}).get("code") in STOP:
                break  # se Reddit blocca, non insistere
            continue
        for it in r.get("items") or []:
            raw = it.get("raw") or {}
            d = quando(raw.get("created_utc") or raw.get("created_at") or it.get("published_at"))
            if d and (ADESSO - d).total_seconds() > 12 * 3600:
                continue
            voti = numero(raw.get("score") if raw.get("score") is not None else raw.get("ups"))
            ore = max((ADESSO - d).total_seconds() / 3600, 0.1) if d else None
            post.append({"it": it, "raw": raw, "d": d, "sub": sub, "voti": voti,
                         "ora": (voti / ore) if (voti and ore) else 0})
    post.sort(key=lambda p: p["ora"], reverse=True)
    righe = [f"## Reddit — {len(subs)} subreddit, {len(post)} post delle ultime 12 ore", *guai]
    for p in post[:20]:
        raw, it = p["raw"], p["it"]
        esterno = raw.get("url_overridden_by_dest") or raw.get("url") or ""
        link = it.get("url") or esterno
        righe.append(f"- r/{p['sub']}: **{leggibile(p['voti'])}** voti ({leggibile(int(p['ora']))}/ora) · "
                     f"{leggibile(raw.get('num_comments'))} commenti · {ora_italiana(p['d'])} — "
                     f"{una_riga(it.get('title') or raw.get('title') or it.get('text'), 160)} — {link}"
                     + (f" (link: {esterno})" if esterno and esterno != link else ""))
    return righe


def leggi_youtube():
    visti, video, guai, domande = set(), [], [], ricerche("youtube")
    for q in domande:
        r = chiedi("youtube", "search", q, "--limit", "10")
        if not r.get("ok"):
            guai.append(problema("YouTube", q, r))
            continue
        for it in r.get("items") or []:
            raw = it.get("raw") or {}
            chiave = raw.get("id") or it.get("url")
            if chiave not in visti:
                visti.add(chiave)
                video.append({"it": it, "raw": raw, "q": q, "viste": numero(raw.get("view_count")) or 0})
    video.sort(key=lambda v: v["viste"], reverse=True)
    for v in video[:10]:  # la data c'è solo leggendo il singolo video
        r = chiedi("youtube", "read", v["it"].get("url"))
        dati = ((r.get("items") or [{}])[0]) if r.get("ok") else {}
        extra = dati.get("raw") or {}
        v["d"] = quando(dati.get("published_at") or extra.get("upload_date") or extra.get("timestamp")
                        or extra.get("published_at"))
    freschi = [v for v in video[:10] if v.get("d") and (ADESSO - v["d"]).total_seconds() <= 72 * 3600]
    righe = [f"## YouTube — {len(domande)} ricerche, {len(freschi)} video degli ultimi 3 giorni (i più visti prima)", *guai]
    for v in freschi:
        it, raw = v["it"], v["raw"]
        minuti = str(round((numero(raw.get("duration")) or 0) / 60, 1)).replace(".", ",")
        righe.append(f"- **{leggibile(v['viste'])}** visualizzazioni · caricato il {v['d'].strftime('%d/%m')} · "
                     f"{it.get('author')} — {una_riga(it.get('title'), 140)} — {it.get('url')} ({minuti} min)")
    return righe


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("x", "reddit", "youtube"):
        sys.exit(__doc__)
    inizio = time.time()
    righe = {"x": leggi_x, "reddit": leggi_reddit, "youtube": leggi_youtube}[sys.argv[1]]()
    righe.append(f"_({sys.argv[1]}: {round(time.time() - inizio)} s)_")
    Path(sys.argv[2]).write_text("\n".join(righe) + "\n\n", encoding="utf-8")


if __name__ == "__main__":
    main()
