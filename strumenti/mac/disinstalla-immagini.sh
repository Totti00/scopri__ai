#!/bin/bash
# Disinstalla la fabbrica di immagini dal Mac (dal 15/12/2026). Istruzioni: routine/immagini-mac.md
# Toglie tutto quello che AppCleaner non vede:
#   1. il servizio che parte ogni minuto (launchd), la configurazione, il diario e i file temporanei;
#   2. il programma draw-things-cli (Homebrew) e i suoi cataloghi in ~/Library/Caches/net;
#   3. avvisa le routine: salva su GitHub il file immagini/SPENTA, così non chiedono più immagini al Mac
#      (senza, aspetterebbero 4 minuti a ogni richiesta prima di arrendersi);
#   4. se vuoi, sposta nel Cestino anche i dati dell'app Draw Things (i modelli, circa 10 GB).
# L'app Draw Things si toglie a parte: AppCleaner, oppure trascinandola nel Cestino.
# Non tocca il radar (it.scopriai.radar), Homebrew, il repository né le immagini salvate a mano.
# Si lancia così:   bash ~/Desktop/Claude/scopri__ai/strumenti/mac/disinstalla-immagini.sh
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
NOME="it.scopriai.immagini"
CONTENITORE="$HOME/Library/Containers/com.liuliu.draw-things"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

echo "Disinstallo la fabbrica di immagini."
echo

# 1. Servizio, configurazione, diario, temporanei
launchctl bootout "gui/$(id -u)/$NOME" 2>/dev/null && echo "✓ servizio fermato" || echo "· servizio già fermo"
rm -f "$HOME/Library/LaunchAgents/$NOME.plist" \
      "$HOME/.config/scopri-immagini.conf" "$HOME/.config/scopri-immagini.tls" \
      "$HOME/Library/Logs/scopri-immagini.log"
rm -rf "${TMPDIR:-/tmp}"/scopri-immagini* "${TMPDIR:-/tmp}"/scopri-prova-immagine*
(cd "$REPO" && git worktree prune 2>/dev/null)
echo "✓ tolti servizio, configurazione, diario e file temporanei"

# 2. Programma draw-things-cli e i suoi cataloghi
if command -v brew >/dev/null 2>&1 && brew list draw-things-cli >/dev/null 2>&1; then
  brew uninstall draw-things-cli >/dev/null 2>&1 && echo "✓ tolto draw-things-cli" || echo "✗ draw-things-cli non tolto: prova «brew uninstall draw-things-cli»"
else
  echo "· draw-things-cli non c'era"
fi
for F in configs.json models.json models_sha256.json uncurated_models_sha256.json; do
  rm -f "$HOME/Library/Caches/net/$F"
done
rmdir "$HOME/Library/Caches/net" 2>/dev/null
echo "✓ tolti i cataloghi del programma"

# 3. Avviso alle routine su GitHub
LAVORO=$(mktemp -d "${TMPDIR:-/tmp}/scopri-spenta.XXXXXX")
if (cd "$REPO" && git fetch -q origin main && git worktree add -q --detach "$LAVORO" origin/main) 2>/dev/null; then
  (
    cd "$LAVORO" || exit 1
    mkdir -p immagini
    printf 'Fabbrica di immagini disinstallata dal Mac il %s.\nLe routine non chiedono più immagini (strumenti/immagine.py esce subito con esito 2).\nPer riattivarla: cancella questo file e rilancia strumenti/mac/installa-immagini.sh.\n' \
      "$(TZ=Europe/Rome date '+%d/%m/%Y %H:%M')" > immagini/SPENTA
    git rm -q -r --ignore-unmatch immagini/richieste immagini/in-corso >/dev/null 2>&1
    git add immagini/SPENTA
    CHI=()
    [ -n "$(git config user.email)" ] || CHI=(-c "user.name=Immagini dal Mac" -c "user.email=immagini-mac@users.noreply.github.com")
    git ${CHI[@]+"${CHI[@]}"} commit -q -m "Fabbrica di immagini disinstallata dal Mac: le routine non chiedono più immagini" || exit 0
    for PROVA in 1 2 3 4; do
      git push -q origin HEAD:main 2>/dev/null && exit 0
      sleep $((PROVA * 3)); git fetch -q origin main && git ${CHI[@]+"${CHI[@]}"} rebase -q FETCH_HEAD >/dev/null 2>&1
    done
    exit 1
  ) && echo "✓ avvisate le routine (immagini/SPENTA su GitHub)" \
    || echo "✗ avviso alle routine non salvato su GitHub: chiedi a Claude di creare immagini/SPENTA"
  (cd "$REPO" && git worktree remove --force "$LAVORO" >/dev/null 2>&1; git worktree prune 2>/dev/null)
else
  echo "✗ GitHub non raggiungibile: avviso alle routine non salvato. Chiedi a Claude di creare immagini/SPENTA"
fi
rm -rf "$LAVORO"

# 4. Dati dell'app Draw Things (modelli): solo se lo vuoi
if [ -d "$CONTENITORE" ]; then
  PESO=$(du -sh "$CONTENITORE" 2>/dev/null | cut -f1)
  echo
  printf "Vuoi spostare nel Cestino anche i dati dell'app Draw Things (modelli e impostazioni, %s)? [s/N] " "${PESO:-?}"
  read -r RISPOSTA
  if [ "$RISPOSTA" = s ] || [ "$RISPOSTA" = S ]; then
    osascript -e 'quit app "Draw Things"' >/dev/null 2>&1; sleep 2
    DEST="$HOME/.Trash/Draw Things - dati $(date +%Y%m%d-%H%M%S)"
    if mv "$CONTENITORE" "$DEST" 2>/dev/null; then
      echo "✓ dati spostati nel Cestino: svuotalo per liberare lo spazio"
    else
      echo "✗ macOS non li ha lasciati spostare: usa AppCleaner sull'app Draw Things, li trova lui"
    fi
  else
    echo "· dati dell'app lasciati dove sono"
  fi
fi

echo
echo "✅ Fabbrica di immagini disinstallata."
echo "   Resta da togliere l'app Draw Things: AppCleaner (toglie anche i dati, se non l'hai fatto qui sopra)"
echo "   oppure trascinandola dalla cartella Applicazioni nel Cestino."
echo "   Le immagini che hai salvato a mano (cartella imm_generate_local) restano dove sono."
