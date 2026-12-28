#!/usr/bin/env python3
"""Statistiche dei post di Scopri AI (dal 17/12/2026).

Tiene il registro di tutti i post in registro/post.csv e ci scrive i numeri veri di Instagram, così lo
statistico (.claude/agents/statistico.md) li può confrontare con i voti dell'analista, gli stili e le scelte.

Uso, dalla cartella del repository:
  python3 strumenti/statistiche.py registro               aggiunge al registro i post nuovi di carousels/ e archivio/
  python3 strumenti/statistiche.py api [--giorni 60]       legge i numeri dalle API di Instagram (serve IG_ACCESS_TOKEN)
  python3 strumenti/statistiche.py importa <file.csv>      legge un export CSV di Meta Business Suite o di Instagram
  python3 strumenti/statistiche.py riepilogo               tabelle per lo statistico (mediane per rubrica, stile, voto…)
  python3 strumenti/statistiche.py segna <cartella> voto=4 "consiglio_seguito=in parte"
                                                           scrive voto e consiglio seguito di un post (regista, Fase C)
Dal 28/12/2026 il registro ha anche l'ora di uscita (colonna «ora», dalle API) e la lunghezza del video dei Reel
(«lunghezza_reel_s», dal file reel.mp4 della cartella); «api» scrive i follower della pagina in registro/follower.csv.

Il token di Instagram non va MAI nel repository, che è pubblico: sta nel Portachiavi del Mac
(strumenti/mac/token-instagram.sh) e arriva qui come variabile d'ambiente IG_ACCESS_TOKEN.
API (21/12/2026): le app nuove di Meta usano l'«Unified login» → host graph.facebook.com (v27.0), permessi
instagram_basic e instagram_manage_insights, account preso da /me/assigned_instagram_accounts. Funzionano ancora
anche i token vecchi del login con Instagram (graph.instagram.com, v25.0) e quelli del login con Facebook
(account Instagram collegato a una Pagina). Il tipo di token si capisce da solo; per forzarlo: IG_API_HOST,
IG_API_VERSION, IG_ACCOUNT_ID. I numeri arrivano con fino a 48 ore di ritardo.
  python3 strumenti/statistiche.py controlla               prova il token (account, permesso delle statistiche)
Esiti: 0 = fatto · 1 = errore · 2 = numeri non disponibili (manca il token, rete assente o token scaduto)
· 4 = token buono ma senza il permesso delle statistiche.
Solo libreria standard di Python (3.9 o più nuovo)."""
import argparse
import csv
import difflib
import io
import json
import os
import re
import ssl
import statistics
import struct
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    ROMA = ZoneInfo('Europe/Rome')
except Exception:  # Python senza zoneinfo: si usa l'ora UTC
    ROMA = timezone.utc

REPO = Path(__file__).resolve().parents[1]
REGISTRO = REPO / 'registro' / 'post.csv'
# Dal 28/12/2026: «ora» di uscita (ora italiana, dalle API) e «lunghezza_reel_s», la lunghezza del video del Reel
# (dal file della cartella): con «durata_media_reel_ms» dice che parte del Reel la gente guarda.
COLONNE = ['data', 'cartella', 'rubrica', 'argomento', 'formato', 'stile', 'tipo', 'voto', 'consiglio_seguito',
           'prima_riga', 'pubblicato_il', 'ora', 'media_id', 'permalink', 'tipo_ig', 'copertura', 'visualizzazioni',
           'mi_piace', 'commenti', 'salvataggi', 'condivisioni', 'interazioni', 'nuovi_follower', 'visite_profilo',
           'durata_media_reel_ms', 'lunghezza_reel_s', 'letto_il', 'giorni_dopo', 'note']
# Follower della pagina, una riga per lettura (dal 28/12/2026): li scrive «api» ogni lunedì
FOLLOWER = REPO / 'registro' / 'follower.csv'
COLONNE_FOLLOWER = ['data', 'follower', 'post', 'fonte']
# Il video del Reel nella cartella del post, in ordine di preferenza
VIDEO_REEL = ['reel.mp4', 'reel-motion.mp4']
NUMERI = ['copertura', 'visualizzazioni', 'mi_piace', 'commenti', 'salvataggi', 'condivisioni', 'interazioni',
          'nuovi_follower', 'visite_profilo', 'durata_media_reel_ms']
# nome della metrica nelle API → colonna del registro
METRICHE = {'reach': 'copertura', 'views': 'visualizzazioni', 'likes': 'mi_piace', 'comments': 'commenti',
            'saved': 'salvataggi', 'shares': 'condivisioni', 'total_interactions': 'interazioni',
            'follows': 'nuovi_follower', 'profile_visits': 'visite_profilo',
            'ig_reels_avg_watch_time': 'durata_media_reel_ms'}
PER_FEED = ['reach', 'views', 'likes', 'comments', 'saved', 'shares', 'total_interactions', 'follows', 'profile_visits']
PER_REEL = ['reach', 'views', 'likes', 'comments', 'saved', 'shares', 'total_interactions', 'ig_reels_avg_watch_time']
RUBRICHE = ['news-lampo', 'news', 'prompt-efficaci', 'prompt', 'curiosita', 'settimana', 'reel']


def oggi():
    return datetime.now(ROMA).date()


# ---------- registro ----------

def leggi_registro():
    if not REGISTRO.exists():
        return []
    with REGISTRO.open(encoding='utf-8', newline='') as f:
        righe = list(csv.DictReader(f))
    return [{c: r.get(c, '') or '' for c in COLONNE} for r in righe]


def scrivi_registro(righe):
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    righe.sort(key=lambda r: (r['data'] or r['pubblicato_il'] or '', r['cartella']))
    with REGISTRO.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        w.writeheader()
        w.writerows(righe)


def prima_riga_di(testo):
    for riga in (testo or '').splitlines():
        if riga.strip():
            return riga.strip()
    return ''


def durata_mp4(percorso):
    """Lunghezza in secondi di un MP4, letta dalla sua intestazione (box «mvhd»), senza programmi esterni.
    Restituisce None se il file non c'è o non si capisce."""
    try:
        with open(percorso, 'rb') as f:
            while True:
                testa = f.read(8)
                if len(testa) < 8:
                    return None
                misura, tipo = struct.unpack('>I4s', testa)
                letti = 8
                if misura == 1:
                    misura, letti = struct.unpack('>Q', f.read(8))[0], 16
                if tipo == b'moov':
                    moov = f.read(misura - letti) if misura else f.read()
                    i = moov.find(b'mvhd')
                    if i < 4:
                        return None
                    corpo = moov[i + 4:]
                    if corpo[0] == 1:
                        scala, durata = struct.unpack('>IQ', corpo[20:32])
                    else:
                        scala, durata = struct.unpack('>II', corpo[12:20])
                    return round(durata / scala, 1) if scala else None
                if misura == 0 or misura < letti:  # box fino alla fine del file o rovinato: niente moov
                    return None
                f.seek(misura - letti, 1)
    except (OSError, struct.error, IndexError):
        return None


def lunghezza_reel(cartella):
    for nome in VIDEO_REEL:
        if (cartella / nome).exists():
            secondi = durata_mp4(cartella / nome)
            return f'{secondi:.1f}' if secondi else ''
    return ''


def dati_cartella(cartella):
    """Quello che si capisce da solo guardando la cartella di un post."""
    nome = cartella.name
    m = re.match(r'(\d{4}-\d{2}-\d{2})-(.+)$', nome)
    data, resto = (m.group(1), m.group(2)) if m else ('', nome)
    rubrica, argomento = '', resto
    for r in RUBRICHE:
        if resto == r or resto.startswith(r + '-'):
            rubrica, argomento = r, resto[len(r) + 1:]
            break
    rubrica = {'prompt-efficaci': 'prompt'}.get(rubrica, rubrica)
    pub = {}
    if (cartella / 'publish.json').exists():
        try:
            pub = json.loads((cartella / 'publish.json').read_text(encoding='utf-8'))
        except Exception:
            pub = {}
    # i post più vecchi (archivio/) hanno nomi diversi: slide e caption anche nella cartella principale o in bozza/
    carosello = (any((cartella / 'exports').glob('slide-01.*')) or any(cartella.glob('slide-01.*'))
                 or any(cartella.glob('bozza/*/slide-01.*')) or (cartella / 'publish.json').exists())
    reel = any((cartella / f).exists() for f in ('reel.mp4', 'caption-reel.txt', 'reel.json'))
    formato = '+'.join(x for x, si in (('carosello', carosello), ('reel', reel)) if si)
    stile = pub.get('stile') or ('tweet' if (cartella / 'tweet.json').exists() else
                                 'carosello' if (cartella / 'index.html').exists() or carosello else '')
    testo = ''
    for f in (cartella / 'pubblicazione' / '01-caption.txt', cartella / 'caption-reel.txt',
              cartella / 'caption.txt', cartella / 'caption-bozza.txt'):
        if f.exists():
            testo = f.read_text(encoding='utf-8')
            break
    if not testo:
        testo = pub.get('caption', '')
    return {'data': data, 'cartella': f'{cartella.parent.name}/{nome}', 'rubrica': rubrica, 'argomento': argomento,
            'formato': formato, 'stile': stile, 'tipo': pub.get('tipo', ''), 'prima_riga': prima_riga_di(testo),
            'lunghezza_reel_s': lunghezza_reel(cartella) if reel else ''}


def comando_registro(_args):
    righe = leggi_registro()
    per_cartella = {r['cartella']: r for r in righe if r['cartella']}
    nuove = 0
    for base in ('archivio', 'carousels'):
        for cartella in sorted((REPO / base).glob('*/')):
            if not re.match(r'\d{4}-\d{2}-\d{2}-', cartella.name):
                continue
            d = dati_cartella(cartella)
            r = per_cartella.get(d['cartella'])
            if r is None:
                r = {c: '' for c in COLONNE}
                righe.append(r)
                per_cartella[d['cartella']] = r
                nuove += 1
            for k, v in d.items():  # completa solo i campi vuoti: non tocca quello che hanno scritto gli agenti
                if v and (not r[k] or k == 'lunghezza_reel_s'):  # la lunghezza si rilegge: il Reel si può rifare
                    r[k] = v
    scrivi_registro(righe)
    print(f'Registro: {len(righe)} post ({nuove} nuovi) → {REGISTRO.relative_to(REPO)}')
    return 0


SEGNABILI = {'voto': {'1', '2', '3', '4', '5'}, 'consiglio_seguito': {'sì', 'in parte', 'no', 'fuori menu'},
             'stile': {'tweet', 'carosello'}, 'formato': None, 'tipo': None, 'note': None}


def comando_segna(args):
    """Scrive voto, consiglio_seguito (e poco altro) nella riga di un post: lo usa il regista alla consegna."""
    valori = {}
    for coppia in args.valori:
        chiave, uguale, valore_ = coppia.partition('=')
        chiave, valore_ = chiave.strip(), valore_.strip()
        if not uguale or chiave not in SEGNABILI:
            print(f'«{coppia}» non va bene: usa colonna=valore, con colonna tra {", ".join(SEGNABILI)}.')
            return 1
        if valore_.lower() == 'si':
            valore_ = 'sì'
        ammessi = SEGNABILI[chiave]
        if ammessi and valore_ not in ammessi:
            print(f'{chiave}: «{valore_}» non è ammesso (valori: {", ".join(sorted(ammessi))}).')
            return 1
        valori[chiave] = valore_
    nome = args.cartella.strip().rstrip('/').split('/')[-1]
    for tentativo in (1, 2):
        righe = leggi_registro()
        trovate = [r for r in righe if r['cartella'].split('/')[-1] == nome]
        if trovate or tentativo == 2:
            break
        comando_registro(None)  # la cartella è nuova: prima la si aggiunge al registro
    if not trovate:
        print(f'Nessun post «{nome}» in carousels/ o archivio/.')
        return 1
    for r in trovate:
        r.update(valori)
    scrivi_registro(righe)
    print(f'Segnato {nome}: ' + ', '.join(f'{k}={v}' for k, v in valori.items()))
    return 0


# ---------- abbinamento tra post di Instagram e righe del registro ----------

def normalizza(testo):
    t = unicodedata.normalize('NFKD', testo or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def somiglianza(a, b):
    """Quanto si somigliano due prime righe già normalizzate (da 0 a 1). Dal 28/12/2026 conta anche quando una
    è l'inizio dell'altra: succede quando su Instagram le prime frasi della caption sono unite in un paragrafo
    solo (Cybercab, Sony), oppure quando la prima riga è stata accorciata."""
    if not a or not b:
        return 0.0
    rapporto = difflib.SequenceMatcher(None, a, b).ratio()
    corta, lunga = sorted((a, b), key=len)
    if len(corta) >= 30:  # sotto i 30 caratteri l'inizio di una frase non basta a riconoscere un post
        rapporto = max(rapporto, difflib.SequenceMatcher(None, corta, lunga[:len(corta)]).ratio())
    return rapporto


def abbina(righe, didascalia, quando, permalink='', media_id=''):
    """Trova la riga del registro che corrisponde a un post pubblicato (stesso link, oppure prima riga simile
    e data vicina). Con media_id (lettura dalle API) salta le righe già legate a un altro post di Instagram,
    così due post non si prendono la stessa riga (dal 28/12/2026). Restituisce la riga o None."""
    if permalink:
        for r in righe:
            if r['permalink'] and r['permalink'].rstrip('/') == permalink.rstrip('/'):
                return r
    cerca = normalizza(prima_riga_di(didascalia))
    if not cerca:
        return None
    migliore, punti = None, 0.0
    for r in righe:
        if not r['prima_riga']:
            continue
        if media_id and r['media_id'] and r['media_id'] != media_id:
            continue
        rapporto = somiglianza(cerca, normalizza(r['prima_riga']))
        try:
            distanza = abs((date.fromisoformat(r['data']) - quando).days) if r['data'] and quando else 0
        except ValueError:
            distanza = 0
        if distanza <= 5 and rapporto > punti:
            migliore, punti = r, rapporto
    return migliore if punti >= 0.75 else None


def riga_nuova(righe, quando, didascalia, nota):
    r = {c: '' for c in COLONNE}
    r.update({'data': quando.isoformat() if quando else '', 'prima_riga': prima_riga_di(didascalia), 'note': nota})
    righe.append(r)
    return r


# ---------- API di Instagram ----------

VERSIONI = {'graph.facebook.com': 'v27.0', 'graph.instagram.com': 'v25.0'}
_CONTESTO = None


def contesto_ssl():
    """Certificati: quelli di Python più quelli del sistema (sul Mac /etc/ssl/cert.pem), così funziona anche con
    i Python che non trovano i certificati da soli."""
    global _CONTESTO
    if _CONTESTO is None:
        _CONTESTO = ssl.create_default_context()
        for f in ('/etc/ssl/cert.pem', '/opt/homebrew/etc/ca-certificates/cert.pem'):
            if os.path.exists(f):
                try:
                    _CONTESTO.load_verify_locations(f)
                except (ssl.SSLError, OSError):
                    pass
        try:
            import certifi  # se c'è, aiuta; se non c'è, pazienza
            _CONTESTO.load_verify_locations(certifi.where())
        except Exception:
            pass
    return _CONTESTO


def apri(url):
    with urllib.request.urlopen(url, timeout=40, context=contesto_ssl()) as risposta:
        return json.loads(risposta.read().decode('utf-8'))


def chiama(url, parametri):
    return apri(f'{url}?{urllib.parse.urlencode(parametri)}')


def errore_api(e):
    try:
        corpo = json.loads(e.read().decode('utf-8'))
        return corpo.get('error', {}).get('message', str(e))
    except Exception:
        return str(e)


class TokenRifiutato(Exception):
    pass


def trova_account(token):
    """Capisce che token è e dove stanno i post. Prova, in ordine: Unified login (graph.facebook.com,
    /me/assigned_instagram_accounts), login con Facebook (Pagina con account Instagram), login con Instagram
    (graph.instagram.com, /me). Restituisce {'base', 'percorso', 'username', 'host', 'modo'}."""
    scelto = os.environ.get('IG_API_HOST', '').strip()
    id_scelto = os.environ.get('IG_ACCOUNT_ID', '').strip()
    errori = []
    for host in ([scelto] if scelto else ['graph.facebook.com', 'graph.instagram.com']):
        base = f"https://{host}/{os.environ.get('IG_API_VERSION') or VERSIONI.get(host, 'v27.0')}"
        if host == 'graph.instagram.com':
            try:
                d = chiama(f'{base}/me', {'fields': 'user_id,username', 'access_token': token})
                return {'base': base, 'percorso': 'me', 'username': d.get('username', ''), 'host': host,
                        'modo': 'login con Instagram'}
            except urllib.error.HTTPError as e:
                errori.append(f'{host} (login con Instagram): {errore_api(e)}')
            continue
        # Unified login: gli account Instagram condivisi con l'app
        conti = []
        try:
            d = chiama(f'{base}/me/assigned_instagram_accounts', {'access_token': token})
            conti = [c['id'] for c in d.get('data', []) if c.get('id')]
            if not conti:
                errori.append(f'{host} (Unified login): nessun account Instagram condiviso con l\'app')
        except urllib.error.HTTPError as e:
            errori.append(f'{host} (Unified login): {errore_api(e)}')
        modo = 'Unified login'
        if not conti:  # login con Facebook: account Instagram collegato a una Pagina
            try:
                d = chiama(f'{base}/me/accounts', {'fields': 'instagram_business_account', 'access_token': token})
                conti = [p['instagram_business_account']['id'] for p in d.get('data', [])
                         if p.get('instagram_business_account', {}).get('id')]
                modo = 'login con Facebook'
            except urllib.error.HTTPError as e:
                errori.append(f'{host} (login con Facebook): {errore_api(e)}')
        if not conti:
            continue
        nomi = {}
        for c in conti:
            try:
                nomi[c] = chiama(f'{base}/{c}', {'fields': 'username', 'access_token': token}).get('username', '')
            except urllib.error.HTTPError:
                nomi[c] = ''
        if id_scelto:
            scelta = id_scelto
        else:
            scelta = next((c for c in conti if nomi.get(c) == 'scopri__ai'), conti[0])
        return {'base': base, 'percorso': scelta, 'username': nomi.get(scelta, ''), 'host': host, 'modo': modo}
    raise TokenRifiutato(' · '.join(errori) or 'nessuna risposta')


def valore(voce):
    if 'values' in voce and voce['values']:
        return voce['values'][0].get('value')
    if 'total_value' in voce:
        return voce['total_value'].get('value')
    return None


def metriche_post(base, token, media_id, nomi):
    """Chiede tutte le metriche insieme; se l'API ne rifiuta una, le richiede una per volta e salta le altre."""
    try:
        dati = chiama(f'{base}/{media_id}/insights', {'metric': ','.join(nomi), 'access_token': token})
        return {v['name']: valore(v) for v in dati.get('data', [])}
    except urllib.error.HTTPError:
        risultato = {}
        for nome in nomi:
            try:
                dati = chiama(f'{base}/{media_id}/insights', {'metric': nome, 'access_token': token})
                for v in dati.get('data', []):
                    risultato[v['name']] = valore(v)
            except urllib.error.HTTPError:
                continue
        return risultato


CAMPI_MEDIA = 'id,caption,media_type,media_product_type,permalink,timestamp'


def leggi_account(token):
    """trova_account con i messaggi per il proprietario. Restituisce (account, esito)."""
    try:
        return trova_account(token), 0
    except TokenRifiutato as e:
        print(f'Meta non accetta il token: {e}')
        print('Token scaduto, copiato a metà o senza permessi? Rifallo e rilancia strumenti/mac/token-instagram.sh.')
    except urllib.error.URLError as e:
        print(f'Rete non raggiungibile ({e.reason}): graph.facebook.com e graph.instagram.com devono essere raggiungibili.')
    return None, 2


def comando_controlla(_args):
    """Prova il token: quale account vede, se legge i post e se ha il permesso delle statistiche."""
    token = os.environ.get('IG_ACCESS_TOKEN', '').strip()
    if not token:
        print('Manca IG_ACCESS_TOKEN.')
        return 2
    conto, esito = leggi_account(token)
    if conto is None:
        return esito
    print(f"Account: @{conto['username'] or conto['percorso']} · {conto['modo']} ({conto['host']})")
    try:
        ultimi = chiama(f"{conto['base']}/{conto['percorso']}/media",
                        {'fields': CAMPI_MEDIA, 'limit': 1, 'access_token': token}).get('data', [])
    except urllib.error.HTTPError as e:
        print(f'Non riesco a leggere i post: {errore_api(e)}')
        print('Manca il permesso instagram_basic (o instagram_business_basic)?')
        return 4
    esito = 0
    if not ultimi:
        print('Nessun post da leggere: il permesso delle statistiche lo vediamo al primo post.')
    else:
        try:
            chiama(f"{conto['base']}/{ultimi[0]['id']}/insights", {'metric': 'reach', 'access_token': token})
            print('Statistiche: ok (il token legge la copertura dei post).')
        except urllib.error.HTTPError as e:
            print(f'Statistiche: NO · {errore_api(e)}')
            print('Aggiungi il permesso instagram_manage_insights (o instagram_business_manage_insights), '
                  'rigenera il token e rilancia token-instagram.sh.')
            esito = 4
    print(f"HOST={conto['host']}")
    return esito


def comando_api(args):
    token = os.environ.get('IG_ACCESS_TOKEN', '').strip()
    if not token:
        print('Manca IG_ACCESS_TOKEN: i numeri non si possono leggere (vedi registro/README.md).')
        return 2
    conto, esito = leggi_account(token)
    if conto is None:
        return esito
    base = conto['base']
    limite = oggi() - timedelta(days=args.giorni)
    try:
        pagina = chiama(f"{base}/{conto['percorso']}/media", {'fields': CAMPI_MEDIA, 'limit': 50, 'access_token': token})
    except urllib.error.HTTPError as e:
        print(f'Instagram ha rifiutato la richiesta dei post: {errore_api(e)} (token senza permessi?)')
        return 2
    except urllib.error.URLError as e:
        print(f"Rete non raggiungibile ({e.reason}): {conto['host']} deve essere raggiungibile.")
        return 2
    media = []
    while True:
        finito = False
        for m in pagina.get('data', []):
            momento = datetime.fromisoformat(m['timestamp'].replace('+0000', '+00:00')).astimezone(ROMA)
            quando = momento.date()
            if quando < limite:
                finito = True
                break
            m['_quando'], m['_ora'] = quando, momento.strftime('%H:%M')
            media.append(m)
        prossima = pagina.get('paging', {}).get('next')
        if finito or not prossima:
            break
        pagina = apri(prossima)

    righe = leggi_registro()
    letti = abbinati = 0
    for m in media:
        r = next((x for x in righe if x['media_id'] == m['id']), None) or \
            abbina(righe, m.get('caption', ''), m['_quando'], m.get('permalink', ''), m['id'])
        if r is None:
            r = riga_nuova(righe, m['_quando'], m.get('caption', ''), 'pubblicato senza cartella nel repository')
        else:
            abbinati += 1
        reel = m.get('media_product_type') == 'REELS'
        r.update({'pubblicato_il': m['_quando'].isoformat(), 'ora': m['_ora'], 'media_id': m['id'],
                  'permalink': m.get('permalink', ''), 'tipo_ig': m.get('media_product_type') or m.get('media_type', '')})
        numeri = metriche_post(base, token, m['id'], PER_REEL if reel else PER_FEED)
        for nome, colonna in METRICHE.items():
            if numeri.get(nome) is not None:
                r[colonna] = str(numeri[nome])
        r['letto_il'] = oggi().isoformat()
        r['giorni_dopo'] = str((oggi() - m['_quando']).days)
        letti += 1
    scrivi_registro(righe)
    print(f'Instagram: {letti} post degli ultimi {args.giorni} giorni letti, {abbinati} abbinati a una cartella.')
    try:
        profilo = chiama(f"{base}/{conto['percorso']}", {'fields': 'followers_count,media_count', 'access_token': token})
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        print(f"Follower non letti: {errore_api(e) if isinstance(e, urllib.error.HTTPError) else e.reason}")
    else:
        if profilo.get('followers_count') is not None:
            segna_follower(profilo['followers_count'], profilo.get('media_count', ''), 'api')
            print(f"Follower: {profilo['followers_count']} → {FOLLOWER.relative_to(REPO)}")
    return 0


def leggi_follower():
    if not FOLLOWER.exists():
        return []
    with FOLLOWER.open(encoding='utf-8', newline='') as f:
        return [{c: r.get(c, '') or '' for c in COLONNE_FOLLOWER} for r in csv.DictReader(f)]


def segna_follower(follower, post, fonte):
    """Una riga per giorno in registro/follower.csv: una lettura nuova dello stesso giorno sostituisce la vecchia."""
    giorno = oggi().isoformat()
    righe = [r for r in leggi_follower() if r['data'] != giorno]
    righe.append({'data': giorno, 'follower': str(follower), 'post': str(post), 'fonte': fonte})
    righe.sort(key=lambda r: r['data'])
    with FOLLOWER.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLONNE_FOLLOWER)
        w.writeheader()
        w.writerows(righe)
    # Lo script del Mac salva su GitHub i file che trova pronti con «git add»: le sue copie vecchie conoscono
    # solo registro/post.csv, quindi follower.csv lo prepariamo da qui (28/12/2026). Fuori da git non fa niente.
    try:
        subprocess.run(['git', 'add', str(FOLLOWER)], cwd=REPO, capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        pass


# ---------- export CSV ----------

SINONIMI = {
    'permalink': ['permalink', 'link'],
    'didascalia': ['descrizione', 'description', 'didascalia', 'caption', 'testo'],
    'quando': ['orario di pubblicazione', 'publish time', 'data di pubblicazione', 'date', 'data'],
    'copertura': ['copertura', 'reach', 'account raggiunti', 'accounts reached'],
    'visualizzazioni': ['visualizzazioni', 'views', 'impressions', 'impression'],
    'mi_piace': ['mi piace', 'likes'],
    'commenti': ['commenti', 'comments'],
    'salvataggi': ['salvataggi', 'saves', 'saved'],
    'condivisioni': ['condivisioni', 'shares'],
    'nuovi_follower': ['follow', 'follower'],
    'visite_profilo': ['visite al profilo', 'profile visits'],
}


def comando_importa(args):
    percorso = Path(args.file)
    testo = percorso.read_text(encoding='utf-8-sig')
    try:
        dialetto = csv.Sniffer().sniff(testo[:4000], delimiters=',;\t')
    except csv.Error:
        dialetto = csv.excel
    tabella = list(csv.DictReader(io.StringIO(testo), dialect=dialetto))
    if not tabella:
        print('Il file è vuoto.')
        return 1
    colonne = {}
    for chiave, nomi in SINONIMI.items():
        for intestazione in tabella[0].keys():
            h = (intestazione or '').strip().lower()
            if any(h == n or h.startswith(n) for n in nomi):
                colonne[chiave] = intestazione
                break
    righe = leggi_registro()
    aggiornati = 0
    for t in tabella:
        quando, ora = None, ''
        grezzo = (t.get(colonne.get('quando', ''), '') or '').strip()
        for formato in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%d %H:%M', '%m/%d/%Y %H:%M', '%d/%m/%Y %H:%M', '%Y-%m-%d', '%d/%m/%Y'):
            try:
                momento = datetime.strptime(grezzo, formato)
            except ValueError:
                continue
            if momento.tzinfo:  # solo con il fuso orario l'ora si può portare all'ora italiana
                ora = momento.astimezone(ROMA).strftime('%H:%M')
            quando = momento.date()
            break
        didascalia = t.get(colonne.get('didascalia', ''), '') or ''
        permalink = t.get(colonne.get('permalink', ''), '') or ''
        r = abbina(righe, didascalia, quando, permalink) or riga_nuova(righe, quando, didascalia, f'dall\'export {percorso.name}')
        if permalink:
            r['permalink'] = permalink
        if quando and not r['pubblicato_il']:
            r['pubblicato_il'] = quando.isoformat()
        if ora and not r['ora']:
            r['ora'] = ora
        for colonna in NUMERI:
            if colonna in colonne:
                v = re.sub(r'[^\d]', '', t.get(colonne[colonna], '') or '')
                if v:
                    r[colonna] = v
        r['letto_il'] = oggi().isoformat()
        if r['pubblicato_il']:
            r['giorni_dopo'] = str((oggi() - date.fromisoformat(r['pubblicato_il'])).days)
        aggiornati += 1
    scrivi_registro(righe)
    print(f'Importati {aggiornati} post da {percorso.name}. Colonne riconosciute: {", ".join(sorted(colonne))}')
    return 0


# ---------- riepilogo ----------

def numero(r, colonna):
    try:
        return float(r[colonna])
    except (TypeError, ValueError):
        return None


def tabella_per(righe, chiave, misure=('copertura', 'salvataggi', 'condivisioni', 'nuovi_follower')):
    gruppi = {}
    for r in righe:
        gruppi.setdefault(r[chiave] or '(vuoto)', []).append(r)
    out = [f'| {chiave} | post | ' + ' | '.join(f'{m} (mediana)' for m in misure) + ' |',
           '|---|---|' + '---|' * len(misure)]
    for nome, gruppo in sorted(gruppi.items(), key=lambda kv: -len(kv[1])):
        celle = []
        for m in misure:
            valori = [v for v in (numero(r, m) for r in gruppo) if v is not None]
            celle.append(f'{statistics.median(valori):.0f}' if valori else '–')
        out.append(f'| {nome} | {len(gruppo)} | ' + ' | '.join(celle) + ' |')
    return '\n'.join(out)


def fascia_oraria(ora):
    """«19:05» → «sera (18-24)»: con pochi post le ore singole non dicono niente, le fasce sì."""
    try:
        h = int((ora or '').split(':')[0])
    except ValueError:
        return ''
    return 'notte (0-6)' if h < 6 else 'mattina (6-12)' if h < 12 else 'pomeriggio (12-18)' if h < 18 else 'sera (18-24)'


def comando_riepilogo(_args):
    righe = leggi_registro()
    con_numeri = [r for r in righe if numero(r, 'copertura') is not None and (numero(r, 'giorni_dopo') or 0) >= 2]
    print(f'# Riepilogo del registro ({oggi().isoformat()})\n')
    print(f'Post nel registro: {len(righe)} · con i numeri (almeno 2 giorni di vita): {len(con_numeri)}')
    ultimo = max((r['letto_il'] for r in righe if r['letto_il']), default='')
    print(f'Ultima lettura dei numeri: {ultimo or "mai"}')
    follower = leggi_follower()
    if follower:
        adesso, prima = follower[-1], (follower[-2] if len(follower) > 1 else None)
        cambio = ''
        if prima and adesso['follower'].isdigit() and prima['follower'].isdigit():
            cambio = f" ({int(adesso['follower']) - int(prima['follower']):+d} dal {prima['data']})"
        print(f"Follower: {adesso['follower']} il {adesso['data']}{cambio} · {FOLLOWER.relative_to(REPO)}")
    print()
    if not con_numeri:
        print('Nessun post ha ancora i numeri: il riepilogo si fa quando arrivano (vedi registro/README.md).')
        return 0
    for chiave in ('rubrica', 'stile', 'formato', 'voto', 'consiglio_seguito'):
        print(tabella_per(con_numeri, chiave) + '\n')
    con_ora = [dict(r, fascia=fascia_oraria(r['ora'])) for r in con_numeri if fascia_oraria(r['ora'])]
    for reel, nome in ((True, 'Reel'), (False, 'caroselli e foto')):
        gruppo = [r for r in con_ora if (r['tipo_ig'] == 'REELS') == reel]
        if gruppo:
            print(f'Ora di uscita (ora italiana), {nome}:\n' + tabella_per(gruppo, 'fascia') + '\n')
    guardati = [r for r in con_numeri if numero(r, 'durata_media_reel_ms') and numero(r, 'lunghezza_reel_s')]
    if guardati:
        print('## Reel: quanto si guardano (guardato in media ÷ lunghezza del video nella cartella)')
        print('| Reel | lunghezza (s) | guardato in media (s) | guardato | copertura | condivisioni |\n|---|---|---|---|---|---|')
        for r in sorted(guardati, key=lambda r: -(numero(r, 'copertura') or 0)):
            lunghezza, visto = numero(r, 'lunghezza_reel_s'), numero(r, 'durata_media_reel_ms') / 1000
            print(f"| {r['cartella'].split('/')[-1] or r['data']} | {lunghezza:.1f} | {visto:.1f} | {100 * visto / lunghezza:.0f}% "
                  f"| {r['copertura']} | {r['condivisioni'] or '–'} |")
        print()
    ordinati = sorted(con_numeri, key=lambda r: numero(r, 'copertura') or 0, reverse=True)
    for titolo, lista in (('I 3 che hanno raggiunto più persone', ordinati[:3]),
                          ('I 3 che ne hanno raggiunte meno', ordinati[-3:][::-1])):
        print(f'## {titolo}')
        for r in lista:
            print(f"- {r['pubblicato_il'] or r['data']} · {r['cartella'] or '(senza cartella)'} · copertura {r['copertura']}"
                  f" · salvataggi {r['salvataggi'] or '–'} · condivisioni {r['condivisioni'] or '–'} · «{r['prima_riga'][:90]}»")
        print()
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='comando', required=True)
    sub.add_parser('registro')
    a = sub.add_parser('api')
    a.add_argument('--giorni', type=int, default=60, help='quanti giorni indietro leggere (di base 60)')
    i = sub.add_parser('importa')
    i.add_argument('file')
    sub.add_parser('riepilogo')
    sub.add_parser('controlla')
    s = sub.add_parser('segna')
    s.add_argument('cartella', help='es. carousels/2026-12-17-news-argomento (basta anche il nome della cartella)')
    s.add_argument('valori', nargs='+', help='es. voto=4 "consiglio_seguito=in parte"')
    args = p.parse_args()
    return {'registro': comando_registro, 'api': comando_api, 'importa': comando_importa,
            'riepilogo': comando_riepilogo, 'segna': comando_segna, 'controlla': comando_controlla}[args.comando](args)


if __name__ == '__main__':
    sys.exit(main())
