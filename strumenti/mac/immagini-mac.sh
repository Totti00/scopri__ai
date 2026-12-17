#!/bin/bash
# Fabbrica di immagini sul Mac (dal 15/12/2026): genera con Draw Things (FLUX.3 [klein]) le immagini
# che le routine nel cloud chiedono su GitHub con strumenti/immagine.py. Istruzioni: routine/immagini-mac.md
#
# La coda sta su GitHub, nel ramo main:
#   immagini/richieste/<id>.json   la routine chiede un'immagine
#   immagini/in-corso/<id>.json    il Mac l'ha presa (la sposta qui e salva subito, così la routine sa che è acceso)
#   immagini/uscite/<id>.jpg       fatta, con accanto <id>.json (prompt, seme, secondi)
#   immagini/uscite/<id>.errore.txt   non riuscita, con il motivo
#
# Come il radar, usa la copia del repository che il proprietario ha già senza toccarla:
# lavora in una cartella temporanea presa da origin/main (git worktree), poi la cancella.
# Le impostazioni di generazione stanno in strumenti/mac/impostazioni-immagini.json (16 passi, CFG 1,
# DDIM Trailing = sampler 16, shift 16, come nell'app): il programma da riga di comando non le trova nel
# catalogo della community e senza quel file fa solo rumore (provato il 15/12/2026).
# Motore (dal 15/12/2026): le immagini le fa l'APP Draw Things, tramite il suo server interno (Impostazioni ›
# API Server, protocollo gRPC, porta 7859), e draw-things-cli fa solo da tramite (--remote). Da solo, il
# programma di Homebrew (26.1128.0) sull'M5 con i modelli 8-bit S dava solo rumore, mentre l'app li usa bene.
# L'app deve restare aperta con il server acceso (si riaccende a mano a ogni avvio dell'app).
# MOTORE=programma nel file di configurazione torna al programma da solo.
# Si aggiorna da solo: se su GitHub c'è una versione nuova di questo file, usa quella (niente git pull a mano).
# Lo fa partire launchd ogni minuto (strumenti/mac/installa-immagini.sh). Se non c'è niente da fare
# esce subito e non scrive niente nel diario. A mano:
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/immagini-mac.sh
set -u
SE_STESSO="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
REPO="${SCOPRI_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

# MODELLO=… e CARTELLA_MODELLI=… li scrive installa-immagini.sh
CONF="${SCOPRI_IMMAGINI_CONF:-$HOME/.config/scopri-immagini.conf}"
MODELLO=""
CARTELLA_MODELLI=""
[ -f "$CONF" ] && . "$CONF"
[ -n "$CARTELLA_MODELLI" ] && export DRAWTHINGS_MODELS_DIR="$CARTELLA_MODELLI"
MOTORE="${MOTORE:-app}"
PORTA_APP="${PORTA_APP:-7859}"
LIMITE_SECONDI="${SCOPRI_IMMAGINI_LIMITE:-900}"   # una sola immagine non può durare più di 15 minuti
export SCADENZA="${SCOPRI_IMMAGINI_SCADENZA:-10800}"  # richieste più vecchie di 3 ore (Mac spento): si scartano

# Un giro alla volta (se il blocco ha più di 45 minuti, il giro precedente si è fermato male)
BLOCCO="${TMPDIR:-/tmp}/scopri-immagini.lock"
if ! mkdir "$BLOCCO" 2>/dev/null; then
  [ -n "$(find "$BLOCCO" -maxdepth 0 -mmin +45 2>/dev/null)" ] || exit 0
  rm -rf "$BLOCCO"; mkdir "$BLOCCO" 2>/dev/null || exit 0
fi
LAVORO=""
PEZZI=""
pulisci() {
  if [ -n "$LAVORO" ]; then cd "$REPO" && git worktree remove --force "$LAVORO" >/dev/null 2>&1; rm -rf "$LAVORO"; git worktree prune >/dev/null 2>&1; fi
  [ -n "$PEZZI" ] && rm -rf "$PEZZI"
  rmdir "$BLOCCO" 2>/dev/null
}
trap pulisci EXIT

cd "$REPO" || { echo "Repository non trovato in $REPO"; exit 1; }
# Niente rete: si riprova al prossimo minuto, senza riempire il diario
git fetch -q origin main 2>/dev/null || exit 0

# Versione nuova su GitHub? Si usa quella (una volta sola per giro)
if [ -z "${SCOPRI_AGGIORNATO:-}" ]; then
  NUOVO="${TMPDIR:-/tmp}/scopri-immagini-nuovo.sh"
  if git show origin/main:strumenti/mac/immagini-mac.sh > "$NUOVO" 2>/dev/null && [ -s "$NUOVO" ] && ! cmp -s "$NUOVO" "$SE_STESSO"; then
    rmdir "$BLOCCO" 2>/dev/null
    trap - EXIT
    SCOPRI_AGGIORNATO=1 SCOPRI_REPO="$REPO" exec /bin/bash "$NUOVO"
  fi
fi

RICHIESTE=$(git ls-tree --name-only origin/main immagini/richieste/ 2>/dev/null | grep '\.json$')
[ -n "$RICHIESTE" ] || exit 0

echo "=== $(TZ=Europe/Rome date '+%d/%m/%Y %H:%M:%S') fabbrica di immagini: $(echo "$RICHIESTE" | wc -l | tr -d ' ') richieste"
LAVORO=$(mktemp -d "${TMPDIR:-/tmp}/scopri-immagini.XXXXXX")
PEZZI=$(mktemp -d "${TMPDIR:-/tmp}/scopri-immagini-pezzi.XXXXXX")
git worktree add -q --detach "$LAVORO" origin/main || { echo "Cartella di lavoro non creata"; exit 1; }
cd "$LAVORO" || exit 1

CHI=()
[ -n "$(git config user.email)" ] || CHI=(-c "user.name=Immagini dal Mac" -c "user.email=immagini-mac@users.noreply.github.com")

# Salva su GitHub. Se qualcun altro ha salvato nel frattempo, rimette il nostro salvataggio sopra il suo e riprova.
salva() {
  git ${CHI[@]+"${CHI[@]}"} commit -q -m "$1" || return 0
  local PROVA
  for PROVA in 1 2 3 4 5; do
    git push -q origin HEAD:main 2>/dev/null && return 0
    sleep $((PROVA * 3))
    git fetch -q origin main && git ${CHI[@]+"${CHI[@]}"} rebase -q FETCH_HEAD >/dev/null 2>&1 || git rebase --abort >/dev/null 2>&1
  done
  echo "Push non riuscito: $1"
  return 1
}

# 1. Presa in carico: le richieste passano in in-corso/ e si salva subito
mkdir -p immagini/in-corso immagini/uscite
IDS=()
for R in $RICHIESTE; do
  ID=$(basename "$R" .json)
  git mv -f "$R" "immagini/in-corso/$ID.json" && IDS+=("$ID")
done
salva "Immagini dal Mac: prese in carico ${#IDS[@]}" || exit 1

# Se manca qualcosa sul Mac, ogni richiesta finisce subito in errore: la routine non aspetta a vuoto
PROBLEMA=""
command -v draw-things-cli >/dev/null 2>&1 || PROBLEMA="draw-things-cli non è installato sul Mac (brew install draw-things-cli)"
[ -z "$PROBLEMA" ] && [ -z "$MODELLO" ] && PROBLEMA="modello non impostato: rilancia strumenti/mac/installa-immagini.sh"

porta_aperta() { (exec 3<>"/dev/tcp/127.0.0.1/$PORTA_APP") >/dev/null 2>&1; }
# Il server dell'app NON si riaccende da solo quando l'app si riapre (provato il 15/12/2026): aprirla non basta.
# Quindi niente attese lunghe: se non risponde, la routine lo sa subito e lo dice al proprietario.
if [ -z "$PROBLEMA" ] && [ "$MOTORE" = app ] && ! porta_aperta; then
  for _ in 1 2 3; do sleep 3; porta_aperta && break; done
  if ! porta_aperta; then
    if pgrep -x "Draw Things" >/dev/null 2>&1; then
      PROBLEMA="l'app Draw Things è aperta ma il suo server è spento: impostazioni › All › API Server › accendi Enable (gRPC). Va riacceso ogni volta che l'app si riapre"
    else
      PROBLEMA="l'app Draw Things è chiusa: aprila e accendi impostazioni › All › API Server › Enable (gRPC), poi lasciala aperta in background"
    fi
  fi
fi
# TLS del server dell'app: si prova senza, e si ricorda quello che funziona
FILE_TLS="$HOME/.config/scopri-immagini.tls"
TLS_APP=$(cat "$FILE_TLS" 2>/dev/null || echo no)

lancia() {   # lancia draw-things-cli con ARGS più gli argomenti dati; imposta ESITO e SECONDI
  INIZIO=$(date +%s)
  draw-things-cli "${ARGS[@]}" "$@" > "$PEZZI/$ID.log" 2>&1 &
  PID=$!
  ESITO=""
  for _ in $(seq 1 "$LIMITE_SECONDI"); do
    kill -0 "$PID" 2>/dev/null || { wait "$PID"; ESITO=$?; break; }
    sleep 1
  done
  if [ -z "$ESITO" ]; then kill "$PID" 2>/dev/null; sleep 2; kill -9 "$PID" 2>/dev/null; ESITO=124; fi
  SECONDI=$(( $(date +%s) - INIZIO ))
}

errore() {   # $1 = id, $2 = motivo
  echo "  ✗ $1: $2"
  printf '%s\n' "$2" > "immagini/uscite/$1.errore.txt"
  git rm -q -f "immagini/in-corso/$1.json"
  git add "immagini/uscite/$1.errore.txt"
  salva "Immagini dal Mac: $1 non riuscita"
}

# 2. Una immagine alla volta, salvata appena è pronta (così la routine può guardarla mentre il Mac fa la successiva)
for ID in ${IDS[@]+"${IDS[@]}"}; do
  F="immagini/in-corso/$ID.json"
  [ -z "$PROBLEMA" ] || { errore "$ID" "$PROBLEMA"; continue; }

  # Campi della richiesta (python3 c'è con gli strumenti di Homebrew)
  CAMPI=$(python3 - "$F" <<'PY'
import json, os, shlex, sys, time
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception as e:
    print("ERRORE=" + shlex.quote(f"richiesta illeggibile: {e}")); sys.exit()
if time.time() - int(d.get("creata", time.time())) > int(os.environ.get("SCADENZA", "10800")):
    print("ERRORE=" + shlex.quote("richiesta scaduta: il Mac era spento o senza rete quando serviva")); sys.exit()
def numero(k, base, minimo, massimo):
    try:
        v = int(d.get(k, base))
    except Exception:
        v = base
    v = max(minimo, min(massimo, v))
    return v - v % 64 if k in ("larghezza", "altezza") else v
misure = "larghezza" in d or "altezza" in d or not d.get("base")
out = {
    "PROMPT": str(d.get("prompt", "")).strip(),
    "LARG": numero("larghezza", 768, 256, 2048) if misure else "",
    "ALT": numero("altezza", 1024, 256, 2048) if misure else "",
    "SEME": d.get("seed") if isinstance(d.get("seed"), int) else "",
    "PASSI": numero("passi", 0, 0, 50) if d.get("passi") else "",
    "BASE": str(d.get("base") or ""),
    "FORZA": d.get("forza", 1.0) if d.get("base") else "",
    "DIAGNOSI": "1" if d.get("diagnosi") else "",
    "MODELLO_RICHIESTA": str(d.get("modello") or ""),
}
for k, v in out.items():
    print(f"{k}={shlex.quote(str(v))}")
PY
)
  ERRORE=""; PROMPT=""; LARG=768; ALT=1024; SEME=""; PASSI=""; BASE=""; FORZA=""; DIAGNOSI=""; MODELLO_RICHIESTA=""
  eval "$CAMPI"
  [ -n "$ERRORE" ] && { errore "$ID" "$ERRORE"; continue; }
  [ -n "$PROMPT" ] || { errore "$ID" "richiesta senza prompt"; continue; }
  case "$BASE" in *..*|/*) errore "$ID" "immagine di partenza non valida: $BASE"; continue ;; esac
  [ -z "$BASE" ] || [ -f "$BASE" ] || { errore "$ID" "immagine di partenza non trovata su GitHub: $BASE"; continue; }
  [ -n "$SEME" ] || SEME=$(( (RANDOM << 15 | RANDOM) % 2147483647 ))

  printf '%s' "$PROMPT" > "$PEZZI/$ID.txt"
  case "$MODELLO_RICHIESTA" in ""|*/*|*..*) MODELLO_GIRO="$MODELLO" ;; *) MODELLO_GIRO="$MODELLO_RICHIESTA" ;; esac
  ARGS=(generate --model "$MODELLO_GIRO" --prompt-file "$PEZZI/$ID.txt"
        --seed "$SEME" --disable-preview --output "$PEZZI/$ID.png")
  if [ "$MOTORE" = app ]; then
    ARGS+=(--remote --remote-url 127.0.0.1 --remote-port "$PORTA_APP")
  else
    ARGS+=(--no-download-missing)
  fi
  [ -f "$LAVORO/strumenti/mac/impostazioni-immagini.json" ] && ARGS+=(--config-file "$LAVORO/strumenti/mac/impostazioni-immagini.json")
  [ -n "$LARG" ] && ARGS+=(--width "$LARG" --height "$ALT")
  [ -n "$PASSI" ] && ARGS+=(--steps "$PASSI")
  MISURE="${LARG}×${ALT}"
  if [ -n "$BASE" ]; then
    # Immagine di partenza: al massimo 1280 px per lato (una foto grande farebbe un'immagine enorme e lentissima)
    PARTENZA="$LAVORO/$BASE"
    LATO=$(sips -g pixelWidth -g pixelHeight "$PARTENZA" 2>/dev/null | awk '/pixel(Width|Height)/ {if ($2 > m) m = $2} END {print m + 0}')
    if [ "${LATO:-0}" -gt 1280 ]; then
      PARTENZA="$PEZZI/base-$ID.png"
      sips -s format png -Z 1280 "$LAVORO/$BASE" --out "$PARTENZA" >/dev/null 2>&1 || PARTENZA="$LAVORO/$BASE"
    fi
    ARGS+=(--image "$PARTENZA" --strength "$FORZA")
    [ -n "$LARG" ] || MISURE="misure dell'originale"
  fi

  echo "  → $ID ($MISURE, seme $SEME${BASE:+, modifica di $BASE})"
  if [ "$MOTORE" = app ]; then
    TLS_ARG=(); [ "$TLS_APP" = no ] && TLS_ARG=(--no-remote-tls)
    lancia ${TLS_ARG[@]+"${TLS_ARG[@]}"}
    # Fallita in pochi secondi: forse il server dell'app vuole (o non vuole) TLS. Si prova l'altro modo.
    if [ "$ESITO" != 0 ] && [ "$SECONDI" -lt 30 ]; then
      if [ "$TLS_APP" = no ]; then TLS_APP=si; TLS_ARG=(); else TLS_APP=no; TLS_ARG=(--no-remote-tls); fi
      echo "  riprovo con TLS: $TLS_APP"
      lancia ${TLS_ARG[@]+"${TLS_ARG[@]}"}
    fi
    [ "$ESITO" = 0 ] && { mkdir -p "$(dirname "$FILE_TLS")"; echo "$TLS_APP" > "$FILE_TLS"; }
  else
    lancia
  fi

  # Il programma può scrivere <nome>-0000.png invece di <nome>.png
  PNG="$PEZZI/$ID.png"
  [ -s "$PNG" ] || PNG=$(ls -t "$PEZZI/$ID"*.png 2>/dev/null | head -1)
  if [ "$ESITO" != 0 ] || [ -z "$PNG" ] || [ ! -s "$PNG" ]; then
    MOTIVO="Draw Things non ha prodotto l'immagine (esito $ESITO dopo ${SECONDI}s)"
    [ "$ESITO" = 124 ] && MOTIVO="Draw Things ci ha messo più di $LIMITE_SECONDI secondi: fermato"
    errore "$ID" "$MOTIVO. Ultime righe: $(tail -c 600 "$PEZZI/$ID.log" | tr '\n' ' ')"
    continue
  fi

  sips -s format jpeg -s formatOptions 92 "$PNG" --out "immagini/uscite/$ID.jpg" >/dev/null 2>&1 \
    || { errore "$ID" "conversione in JPG non riuscita"; continue; }
  LARG=$(sips -g pixelWidth "$PNG" 2>/dev/null | awk '/pixelWidth/ {print $2}')
  ALT=$(sips -g pixelHeight "$PNG" 2>/dev/null | awk '/pixelHeight/ {print $2}')
  if [ -n "$DIAGNOSI" ]; then
    CARTELLA_DT="${CARTELLA_MODELLI:-$HOME/Library/Containers/com.liuliu.draw-things/Data/Documents/Models}"
    {
      echo "comando: draw-things-cli ${ARGS[*]}"
      echo "motore: $MOTORE (porta $PORTA_APP, TLS $TLS_APP)"
      echo "brew: $(brew list --versions draw-things-cli 2>/dev/null)"
      echo "mac: $(sysctl -n hw.model 2>/dev/null) · $(sysctl -n machdep.cpu.brand_string 2>/dev/null) · macOS $(sw_vers -productVersion 2>/dev/null) · RAM $(( $(sysctl -n hw.memsize 2>/dev/null || echo 0) / 1073741824 )) GB"
      echo "app Draw Things: $(defaults read /Applications/Draw\ Things.app/Contents/Info CFBundleShortVersionString 2>/dev/null)"
      echo "file nella cartella dei modelli ($CARTELLA_DT):"
      ls -la "$CARTELLA_DT" 2>&1 | grep -iE 'flux_3|qwen|klein|vae|ae_' | head -30
      echo "modelli flux_3 secondo il programma:"
      draw-things-cli models list 2>&1 | grep -iE 'flux_3' | head
    } > "$PEZZI/$ID.diagnosi" 2>&1
  fi
  python3 - "$F" "immagini/uscite/$ID.json" "$MODELLO_GIRO" "$SEME" "$SECONDI" "$LARG" "$ALT" "$PEZZI/$ID.log" "$PEZZI/$ID.diagnosi" <<'PY'
import json, os, re, sys, time
richiesta = json.load(open(sys.argv[1], encoding="utf-8"))
def coda(percorso, quanti=3000):
    if not os.path.exists(percorso):
        return ""
    testo = open(percorso, encoding="utf-8", errors="replace").read()
    testo = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\r", "\n", testo)   # niente codici del terminale
    testo = "\n".join(r for r in testo.splitlines() if r.strip())
    return testo[-quanti:]
richiesta["registro"] = coda(sys.argv[8])
if os.path.exists(sys.argv[9]):
    richiesta["diagnosi"] = coda(sys.argv[9], 6000)
richiesta.update({
    "modello": sys.argv[3], "seed": int(sys.argv[4]), "secondi": int(sys.argv[5]),
    "larghezza": int(sys.argv[6] or 0), "altezza": int(sys.argv[7] or 0),
    "fatta": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
})
json.dump(richiesta, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
  git rm -q -f "$F"
  git add "immagini/uscite/$ID.jpg" "immagini/uscite/$ID.json"
  salva "Immagine dal Mac: $ID (${SECONDI}s)" && echo "  ✓ $ID in ${SECONDI}s"
done
exit 0
