#!/bin/bash
# Radar dal Mac (dal 15/12/2026): legge X, Reddit e YouTube con Agent-Reach, in parallelo, e salva l'elenco su GitHub
# in notizie/mac/AAAA-MM-GG-HHMM.md, mezz'ora prima del radar nel cloud (che lo legge).
# Lo fa partire launchd alle 7:00, 12:30, 18:30 e 22:30 (strumenti/mac/installa.sh). Si può lanciare anche a mano:
#     bash ~/scopri__ai/strumenti/mac/radar-mac.sh
set -u
REPO="${SCOPRI_REPO:-$HOME/scopri__ai}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
echo "=== $(date '+%d/%m/%Y %H:%M') radar dal Mac"
cd "$REPO" || { echo "Repository non trovato in $REPO"; exit 1; }

git checkout -q main 2>/dev/null
git pull -q --rebase origin main || echo "git pull non riuscito: continuo con la copia che c'è"

ORA=$(TZ=Europe/Rome date +%Y-%m-%d-%H%M)
TMP=$(mktemp -d)
for FONTE in x reddit youtube; do
  uv run --no-project --quiet strumenti/mac/leggi.py "$FONTE" "$TMP/$FONTE.md" > "$TMP/$FONTE.log" 2>&1 &
done
wait
for FONTE in x reddit youtube; do
  [ -s "$TMP/$FONTE.md" ] || printf '## %s\n- ⚠️ %s: il programma si è fermato — %s\n\n' "$FONTE" "$FONTE" "$(tail -c 300 "$TMP/$FONTE.log" | tr '\n' ' ')" > "$TMP/$FONTE.md"
done

mkdir -p notizie/mac
USCITA="notizie/mac/$ORA.md"
{
  echo "# Elenco dal Mac — $(TZ=Europe/Rome date '+%d/%m/%Y %H:%M')"
  echo
  echo "Fatto da strumenti/mac/radar-mac.sh con Agent-Reach. Sono segnali, non conferme: ogni notizia si verifica come dice fonti.md."
  echo
  cat "$TMP/x.md" "$TMP/reddit.md" "$TMP/youtube.md"
} > "$USCITA"
rm -rf "$TMP"

git add "$USCITA"
git commit -q -m "Radar dal Mac: $ORA" || { echo "Niente da salvare"; exit 0; }
for PROVA in 1 2 3 4; do
  if git push -q origin HEAD:main; then echo "Salvato: $USCITA"; exit 0; fi
  sleep $((PROVA * 5))
  git pull -q --rebase origin main
done
echo "Push non riuscito: l'elenco resta solo sul Mac ($USCITA)"
exit 1
