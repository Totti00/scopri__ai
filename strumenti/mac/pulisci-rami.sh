#!/bin/bash
# Pulizia dei rami claude/... su GitHub (dal 17/12/2026).
# Ogni sessione delle routine crea un ramo claude/...; il lavoro vero va su main, i rami restano lì e si accumulano.
# Il 17/12/2026 il lavoro dei 93 rami vecchi è stato riportato su main e i rami sono salvati tutti nel ramo
# backup/rami-claude-2026-12-17. La sessione nel cloud non ha il permesso di cancellarli: lo fa questo script dal Mac.
# Cancella SOLO i rami salvati in quel backup o già contenuti in main; gli altri li elenca e li lascia stare.
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/pulisci-rami.sh         → mostra cosa cancellerebbe
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/pulisci-rami.sh --vai   → cancella davvero
set -u
REPO="${SCOPRI_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
BACKUP="backup/rami-claude-2026-12-17"
cd "$REPO" || { echo "Repository non trovato in $REPO"; exit 1; }
git fetch -q --prune origin || { echo "git fetch non riuscito"; exit 1; }

SALVATI=" "
if git rev-parse -q --verify "origin/$BACKUP" >/dev/null; then
  # i genitori del commit di backup sono le punte dei rami salvati (letti dal commit grezzo: vale anche nelle copie "shallow")
  SALVATI=" $(git cat-file -p "origin/$BACKUP" | awk '/^parent /{printf "%s ", $2}') "
fi
VIA=()
TENUTI=0
for RAMO in $(git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin/claude/); do
  SHA=$(git rev-parse "origin/$RAMO")
  if [[ "$SALVATI" == *" $SHA "* ]] || git merge-base --is-ancestor "$SHA" origin/main 2>/dev/null; then
    VIA+=("$RAMO")
  else
    echo "Tengo $RAMO: ha lavoro che non è su main (controllalo prima di cancellarlo)"
    TENUTI=$((TENUTI + 1))
  fi
done

echo "Rami da cancellare: ${#VIA[@]} · da tenere: $TENUTI"
[ "${#VIA[@]}" -gt 0 ] || exit 0
if [ "${1:-}" != "--vai" ]; then
  printf '  %s\n' "${VIA[@]}"
  echo "Era solo una prova. Per cancellarli davvero:  bash $0 --vai"
  exit 0
fi
for ((i = 0; i < ${#VIA[@]}; i += 25)); do
  git push -q origin --delete "${VIA[@]:i:25}" || { echo "Cancellazione non riuscita (permessi di GitHub?)"; exit 1; }
done
echo "✅ Cancellati ${#VIA[@]} rami. Il ramo $BACKUP resta: si può cancellare quando non serve più."
