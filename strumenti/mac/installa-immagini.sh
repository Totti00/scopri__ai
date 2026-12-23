#!/bin/bash
# Installa la fabbrica di immagini sul Mac (dal 15/12/2026). Istruzioni: routine/immagini-mac.md
#   1. controlla che ci siano draw-things-cli e il modello FLUX.3 [klein] scaricato con Draw Things;
#   2. controlla che il server dell'app Draw Things sia acceso (le immagini le fa l'app);
#   3. fa un'immagine di prova e te la apre;
#   4. fa partire strumenti/mac/immagini-mac.sh ogni minuto con launchd.
# Si lancia una volta sola:   bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa-immagini.sh
# Un modello diverso:         MODELLO=<nome del file> bash …/installa-immagini.sh
# Per toglierla:              launchctl bootout gui/$(id -u)/it.scopriai.immagini
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
NOME="it.scopriai.immagini"
PLIST="$HOME/Library/LaunchAgents/$NOME.plist"
CONF="$HOME/.config/scopri-immagini.conf"
CONTENITORE="$HOME/Library/Containers/com.liuliu.draw-things/Data/Documents/Models"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

# 1. Il programma
if ! command -v draw-things-cli >/dev/null 2>&1; then
  echo "❌ Manca draw-things-cli. Installalo con:"
  echo "     brew install draw-things-cli"
  echo "   poi rilancia questo comando."
  exit 1
fi
echo "✓ draw-things-cli $(draw-things-cli --version 2>/dev/null | head -1)"

# 2. Il modello: prima cerca nella cartella del programma, poi in quella dell'app Draw Things.
# «models list» ha una colonna yes/no (scaricato sì o no): si leggono le righe con «yes»
# (provato il 15/12/2026: --downloaded-only non funziona con tutte le versioni del programma).
scaricati() {   # nomi dei file dei modelli scaricati, uno per riga
  draw-things-cli models list 2>/dev/null \
    | grep -E '[[:space:]](official|community|custom|local|imported)[[:space:]]+yes([[:space:]]|$)' | awk '{print $1}'
  draw-things-cli models list --downloaded-only 2>/dev/null | awk '$1 ~ /\.(ckpt|safetensors)$/ {print $1}'
}
cerca() {   # il modello FLUX.3 klein scaricato: prima l'8-bit (i8x, q8p), poi l'esatto, mai il Base
  scaricati | sort -u | grep -iE 'flux[._-]?3' | grep -i 'klein' | grep -viE 'base|lora' \
    | awk '{ n = tolower($0); p = (n ~ /i8x|q8|8bit|8_bit|8-bit/) ? 0 : (n ~ /f16|bf16|exact/) ? 1 : (n ~ /i4x|i6x|q[3-6]|[3-6]bit|[3-6]_bit/) ? 3 : 2; print p "\t" $0 }' \
    | sort | head -1 | cut -f2
}
CARTELLA_MODELLI=""
MODELLO="${MODELLO:-}"
if [ -z "$MODELLO" ]; then
  MODELLO=$(cerca)
  if [ -z "$MODELLO" ] && [ -d "$CONTENITORE" ]; then
    MODELLO=$(DRAWTHINGS_MODELS_DIR="$CONTENITORE" cerca)
    [ -n "$MODELLO" ] && CARTELLA_MODELLI="$CONTENITORE"
  fi
elif ! scaricati | grep -qxF "$MODELLO" && [ -d "$CONTENITORE" ] \
     && DRAWTHINGS_MODELS_DIR="$CONTENITORE" scaricati | grep -qxF "$MODELLO"; then
  CARTELLA_MODELLI="$CONTENITORE"
fi
if [ -z "$MODELLO" ]; then
  echo "❌ Non trovo FLUX.3 [klein] tra i modelli scaricati."
  echo "   Aprilo in Draw Things e scarica «FLUX.3 [klein] 5.6B (8-bit S)», poi rilancia."
  echo "   Questi sono i modelli klein che il programma conosce:"
  draw-things-cli models list 2>/dev/null | grep -i klein | head -20
  exit 1
fi
DOVE=""
[ -n "$CARTELLA_MODELLI" ] && DOVE=" (dalla cartella dell'app Draw Things)"
echo "✓ modello: $MODELLO$DOVE"
mkdir -p "$(dirname "$CONF")"
printf 'MODELLO=%q\nCARTELLA_MODELLI=%q\n' "$MODELLO" "$CARTELLA_MODELLI" > "$CONF"

# 3. Il server dell'app Draw Things: le immagini le fa l'app (draw-things-cli da solo, sull'M5 con i modelli
#    8-bit S, dava solo rumore: provato il 15/12/2026)
PORTA_APP=7859
porta_aperta() { (exec 3<>"/dev/tcp/127.0.0.1/$PORTA_APP") >/dev/null 2>&1; }
if ! porta_aperta; then
  pgrep -x "Draw Things" >/dev/null 2>&1 || open -g -a "Draw Things" >/dev/null 2>&1
  echo "… aspetto il server dell'app Draw Things (porta $PORTA_APP)"
  for _ in $(seq 1 20); do sleep 3; porta_aperta && break; done
fi
if ! porta_aperta; then
  echo "❌ L'app Draw Things non risponde sulla porta $PORTA_APP."
  echo "   Apri l'app → impostazioni (scheda «All») → «API Server»: accendi «Enable» con il protocollo «gRPC»."
  echo "   Poi rilancia questo comando."
  exit 1
fi
echo "✓ server dell'app Draw Things acceso"

# 4. Immagine di prova (la fa l'app)
PROVA="${TMPDIR:-/tmp}/scopri-prova-immagine.png"
REGISTRO="${TMPDIR:-/tmp}/scopri-prova-immagine.log"
echo "… immagine di prova (la prima volta ci mette un po': carica il modello)"
prova() {
  rm -f "$PROVA"
  draw-things-cli generate --model "$MODELLO" --width 768 --height 1024 --seed 42 \
    --remote --remote-url 127.0.0.1 --remote-port "$PORTA_APP" "$@" \
    --config-file "$REPO/strumenti/mac/impostazioni-immagini.json" --disable-preview --output "$PROVA" \
    --prompt "Studio product photograph, shot on a 70mm lens at eye level, vertical composition. In the center of the frame stands a sculpture of a classic lightbulb made of clear glass and polished chrome, about the size of a hand, resting upright on a low square plinth of brushed dark steel. Inside the glass, a thin coiled filament glows a soft electric cobalt blue, and the chrome screw base reflects a stretched strip of white light. A small chip on the front edge of the plinth catches a highlight. A narrow cool white key light comes from the upper left and draws a crisp highlight along the curve of the glass, while a cobalt blue rim light from behind on the right outlines the bulb and casts a faint blue glow on the plinth. Long soft shadows fall toward the lower right. The plinth and the surfaces are plain and unmarked. The background is a smooth seamless gradient from deep navy at the top to near black at the bottom." \
    > "$REGISTRO" 2>&1
  [ -s "$PROVA" ] || PROVA=$(ls -t "${TMPDIR:-/tmp}"/scopri-prova-immagine*.png 2>/dev/null | head -1)
  [ -n "$PROVA" ] && [ -s "$PROVA" ]
}
INIZIO=$(date +%s)
TLS=no
if ! prova --no-remote-tls; then TLS=si; prova || TLS=""; fi
if [ -z "$TLS" ]; then
  echo "❌ La prova non ha prodotto l'immagine. Ultime righe del programma:"
  tail -20 "$REGISTRO"
  exit 1
fi
mkdir -p "$HOME/.config"; echo "$TLS" > "$HOME/.config/scopri-immagini.tls"
echo "✓ prova riuscita in $(( $(date +%s) - INIZIO )) secondi: controlla che sia una lampadina di vetro, non rumore"
open "$PROVA" 2>/dev/null

# Se era stata disinstallata, si toglie l'avviso alle routine (immagini/SPENTA su GitHub)
if (cd "$REPO" && git fetch -q origin main && git cat-file -e origin/main:immagini/SPENTA) 2>/dev/null; then
  LAVORO=$(mktemp -d "${TMPDIR:-/tmp}/scopri-accesa.XXXXXX")
  if (cd "$REPO" && git worktree add -q --detach "$LAVORO" origin/main) 2>/dev/null; then
    ( cd "$LAVORO" && git rm -q immagini/SPENTA && git commit -q -m "Fabbrica di immagini di nuovo installata sul Mac" && git push -q origin HEAD:main ) \
      && echo "✓ le routine possono di nuovo chiedere immagini (tolto immagini/SPENTA)" \
      || echo "✗ non sono riuscito a togliere immagini/SPENTA da GitHub: chiedi a Claude di cancellarlo"
    (cd "$REPO" && git worktree remove --force "$LAVORO" >/dev/null 2>&1; git worktree prune 2>/dev/null)
  fi
  rm -rf "$LAVORO"
fi

# 5. Ogni minuto con launchd
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$NOME</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$REPO/strumenti/mac/immagini-mac.sh</string></array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>SCOPRI_REPO</key><string>$REPO</string>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartInterval</key><integer>60</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/scopri-immagini.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/scopri-immagini.log</string>
</dict>
</plist>
EOF
launchctl bootout "gui/$(id -u)/$NOME" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo
echo "✅ Fabbrica di immagini installata: ogni minuto guarda se le routine hanno chiesto un'immagine."
echo "   Il diario è in ~/Library/Logs/scopri-immagini.log"
echo "   Il Mac deve restare sveglio come per il radar (routine/radar-mac.md, passi 4–6)."
