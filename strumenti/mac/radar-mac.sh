#!/bin/bash
# Radar dal Mac (dal 15/12/2026): legge X, Reddit e YouTube con Agent-Reach, in parallelo, e salva l'elenco su GitHub
# in notizie/mac/AAAA-MM-GG-HHMM.md, mezz'ora prima delle routine nel cloud (che lo leggono).
# Usa la copia del repository che il proprietario ha già (anche quella su cui lavora) senza toccarla:
# lavora in una cartella temporanea presa da origin/main (git worktree), poi la cancella.
# Così non cambia il ramo e non tocca le modifiche non salvate del proprietario.
# Lo fa partire launchd alle 7:00, 12:30, 18:30 e 22:30 (strumenti/mac/installa.sh). A mano:
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/radar-mac.sh
set -u
REPO="${SCOPRI_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
echo "=== $(TZ=Europe/Rome date '+%d/%m/%Y %H:%M') radar dal Mac ($REPO)"
cd "$REPO" || { echo "Repository non trovato in $REPO"; exit 1; }
git fetch -q origin main || { echo "git fetch non riuscito: rete assente o permessi di GitHub"; exit 1; }

LAVORO=$(mktemp -d "${TMPDIR:-/tmp}/scopri-radar.XXXXXX")
PEZZI=$(mktemp -d "${TMPDIR:-/tmp}/scopri-pezzi.XXXXXX")
pulisci() { cd "$REPO" && git worktree remove --force "$LAVORO" >/dev/null 2>&1; rm -rf "$LAVORO" "$PEZZI"; git worktree prune >/dev/null 2>&1; }
trap pulisci EXIT
git worktree add -q --detach "$LAVORO" origin/main || { echo "Cartella di lavoro non creata"; exit 1; }
cd "$LAVORO" || exit 1

ORA=$(TZ=Europe/Rome date +%Y-%m-%d-%H%M)
for FONTE in x reddit youtube; do
  uv run --no-project --quiet strumenti/mac/leggi.py "$FONTE" "$PEZZI/$FONTE.md" > "$PEZZI/$FONTE.log" 2>&1 &
done
wait
for FONTE in x reddit youtube; do
  [ -s "$PEZZI/$FONTE.md" ] || printf '## %s\n- ⚠️ %s: il programma si è fermato — %s\n\n' "$FONTE" "$FONTE" "$(tail -c 300 "$PEZZI/$FONTE.log" | tr '\n' ' ')" > "$PEZZI/$FONTE.md"
done

mkdir -p notizie/mac
USCITA="notizie/mac/$ORA.md"
{
  echo "# Elenco dal Mac — $(TZ=Europe/Rome date '+%d/%m/%Y %H:%M')"
  echo
  echo "Fatto da strumenti/mac/radar-mac.sh con Agent-Reach. Sono segnali, non conferme: ogni notizia si verifica come dice fonti.md."
  echo
  cat "$PEZZI/x.md" "$PEZZI/reddit.md" "$PEZZI/youtube.md"
} > "$USCITA"

CHI=()
[ -n "$(git config user.email)" ] || CHI=(-c "user.name=Radar dal Mac" -c "user.email=radar-mac@users.noreply.github.com")
git add "$USCITA"
git ${CHI[@]+"${CHI[@]}"} commit -q -m "Radar dal Mac: $ORA" || { echo "Niente da salvare"; exit 0; }
for PROVA in 1 2 3 4; do
  if git push -q origin HEAD:main; then echo "Salvato: $USCITA"; exit 0; fi
  sleep $((PROVA * 5))
  git fetch -q origin main && git ${CHI[@]+"${CHI[@]}"} rebase -q FETCH_HEAD
done
echo "Push non riuscito: l'elenco non è arrivato su GitHub"
exit 1
