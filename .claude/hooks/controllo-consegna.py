#!/usr/bin/env python3
"""Controllo automatico della consegna (dal 17/12/2026).

Parte da solo quando il costruttore-post o il costruttore-reel sta per chiudere: è un hook "Stop" scritto nella loro
intestazione (.claude/agents/), che Claude Code esegue come "SubagentStop". Le regole scritte un agente le può
dimenticare; questo controllo no.

- In modo bozza non controlla niente.
- In modo finale (il post ha publish.json, il Reel ha reel.mp4) controlla che ci sia tutto quello che chiede CLAUDE.md
  ("Cosa consegnare per ogni post") e che le caption non abbiano ERRORI per caption_check.py (gli avvisi restano permessi:
  il costruttore li spiega al regista).
- Se manca qualcosa rimanda il costruttore al lavoro con l'elenco ({"decision": "block", "reason": …}).
- Non lo rimanda due volte di fila (stop_hook_active): la seconda volta lo lascia chiudere e scrive i problemi rimasti in
  <cartella>/controllo-consegna.txt, così il regista li vede.
Non si ferma mai per un errore suo: nel dubbio lascia chiudere."""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CHECK = REPO / '.claude' / 'skills' / 'scopri-carousel' / 'scripts' / 'caption_check.py'
FILE_PROBLEMI = 'controllo-consegna.txt'


def trova_cartella(messaggio):
    """La cartella del post: l'ultima citata nel messaggio finale del costruttore, altrimenti quella toccata
    più di recente (nelle ultime 3 ore)."""
    citate = re.findall(r'carousels/(\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*)', messaggio or '')
    for nome in reversed(citate):
        c = REPO / 'carousels' / nome
        if c.is_dir():
            return c
    migliore, quando = None, time.time() - 3 * 3600
    for c in (REPO / 'carousels').glob('*/'):
        try:
            ultimo = max((f.stat().st_mtime for f in c.rglob('*') if f.is_file() and '/media/' not in str(f)), default=0)
        except OSError:
            continue
        if ultimo > quando:
            migliore, quando = c, ultimo
    return migliore


def errori_caption(file, tipo, formato, stili, parole):
    """Gli errori della caption (gli avvisi non contano). Prova gli stili indicati: basta che uno vada bene."""
    if not CHECK.exists():
        return []
    risultati = []
    for stile in stili:
        cmd = [sys.executable, str(CHECK), str(file), '--formato', formato, '--stile', stile, '--json']
        if tipo:
            cmd += ['--tipo', tipo]
        if parole:
            cmd += ['--parole', ','.join(parole)]
        try:
            uscita = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            dati = json.loads(uscita.stdout)
        except Exception:
            return []  # il controllo stesso non è partito: non si blocca nessuno per questo
        errori = [f"{c['controllo']}: {c['messaggio']}" for c in dati.get('controlli', []) if c.get('esito') == 'errore']
        if not errori:
            return []
        risultati.append((stile, errori))
    stile, errori = risultati[0]
    return [f'{file.name} (stile {stile}) — {e}' for e in errori]


def controlla_post(c):
    problemi = []
    try:
        pub = json.loads((c / 'publish.json').read_text(encoding='utf-8'))
    except Exception:
        return ['publish.json non si legge (JSON non valido)']
    if not any((c / 'exports').glob('slide-01.*')):
        problemi.append('mancano le slide esportate (exports/slide-01…)')
    if not (c / 'exports' / 'contact-sheet.jpg').exists():
        problemi.append('manca exports/contact-sheet.jpg')
    caption = c / 'pubblicazione' / '01-caption.txt'
    if not caption.exists():
        problemi.append('manca pubblicazione/01-caption.txt: lancia il pacchetto di pubblicazione (npm run publish o publish-pack.py)')
    else:
        stile = pub.get('stile') or 'carosello'
        problemi += errori_caption(caption, pub.get('tipo'), 'carosello', [stile], pub.get('parole') or [])
    if not (c / 'pubblicazione' / '02-testi-alternativi.txt').exists():
        problemi.append('manca pubblicazione/02-testi-alternativi.txt (i testi alternativi in publish.json)')
    for nome in ('copy.md', 'fonti.md', 'note.md'):
        if not (c / nome).exists():
            problemi.append(f'manca {nome}')
    note = c / 'note.md'
    if note.exists() and 'musica consigliata' not in note.read_text(encoding='utf-8').lower():
        problemi.append('in note.md manca la sezione "## Musica consigliata"')
    return problemi


def controlla_reel(c):
    problemi = []
    caption = c / 'caption-reel.txt'
    if not caption.exists():
        problemi.append('manca caption-reel.txt')
    else:
        tipo, parole = None, []
        if (c / 'publish.json').exists():
            try:
                pub = json.loads((c / 'publish.json').read_text(encoding='utf-8'))
                tipo, parole = pub.get('tipo'), pub.get('parole') or []
            except Exception:
                pass
        tweet = False
        try:
            tweet = 'reel' in json.loads((c / 'tweet.json').read_text(encoding='utf-8'))
        except Exception:
            pass
        stili = ['tweet', 'carosello'] if tweet or not (c / 'reel.json').exists() else ['carosello', 'tweet']
        problemi += errori_caption(caption, tipo, 'reel', stili, parole)
    if not (c / 'reel-copertina.jpg').exists():
        problemi.append('manca reel-copertina.jpg')
    for nome in ('fonti.md', 'note.md'):
        if not (c / nome).exists():
            problemi.append(f'manca {nome} (il Reel senza carosello li scrive il costruttore del Reel)')
    return problemi


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        dati = {}
    agente = dati.get('agent_type') or ''
    cartella = trova_cartella(dati.get('last_assistant_message', ''))
    if cartella is None:
        return
    if agente.endswith('costruttore-reel'):
        problemi = controlla_reel(cartella) if (cartella / 'reel.mp4').exists() else []
    else:
        problemi = controlla_post(cartella) if (cartella / 'publish.json').exists() else []
    registro = cartella / FILE_PROBLEMI
    if not problemi:
        if registro.exists():
            registro.unlink()
        return
    elenco = '\n'.join(f'- {p}' for p in problemi)
    rel = cartella.relative_to(REPO)
    if dati.get('stop_hook_active'):
        registro.write_text(f'Controllo automatico della consegna ({time.strftime("%d/%m/%Y %H:%M")}): '
                            f'problemi rimasti dopo il secondo giro.\n{elenco}\n', encoding='utf-8')
        return
    print(json.dumps({'decision': 'block',
                      'reason': f'Controllo automatico della consegna (CLAUDE.md, "Cosa consegnare per ogni post"): '
                                f'in {rel} manca ancora qualcosa. Sistema questi punti e poi chiudi di nuovo:\n{elenco}'},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass  # mai bloccare un costruttore per un errore del controllo
    sys.exit(0)
