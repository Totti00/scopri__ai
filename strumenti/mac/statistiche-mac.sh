#!/bin/bash
# Statistiche dal Mac (dal 17/12/2026): legge i numeri dei post con le API di Instagram e li salva su GitHub
# in registro/post.csv. Le routine nel cloud (statistico del lunedì) li leggono da lì.
# Il token di Instagram resta SOLO nel Portachiavi del Mac (strumenti/mac/token-instagram.sh): mai su GitHub, che è pubblico.
# Come il radar, lavora in una cartella temporanea presa da origin/main (git worktree), poi la cancella:
# non cambia il ramo e non tocca le modifiche non salvate del proprietario.
# Lo fa partire launchd il lunedì alle 7:15 (strumenti/mac/installa-statistiche.sh). A mano:
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/statistiche-mac.sh
set -u
REPO="${SCOPRI_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
SERVIZIO="scopri-ai-instagram"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
echo "=== $(TZ=Europe/Rome date '+%d/%m/%Y %H:%M') statistiche dal Mac ($REPO)"

TOKEN=$(security find-generic-password -a "$USER" -s "$SERVIZIO" -w 2>/dev/null) || {
  echo "Token di Instagram non trovato nel Portachiavi: lancia  bash $REPO/strumenti/mac/token-instagram.sh"; exit 2; }

# Tipo di token, scritto da token-instagram.sh (21/12/2026): graph.facebook.com = Unified login delle app nuove,
# graph.instagram.com = login con Instagram delle app vecchie.
IG_API_HOST=$(sed -n 's/^IG_API_HOST=//p' "$HOME/.config/scopri-statistiche.conf" 2>/dev/null | tail -1)
export IG_API_HOST

if [ "$IG_API_HOST" = "graph.facebook.com" ]; then
  # Unified login: la scadenza la decide la configurazione dell'app su Meta (per esempio «mai»). Niente da rinnovare.
  echo "Token Unified login: niente da rinnovare (se scade, rifallo e rilancia token-instagram.sh)"
else
  # Login con Instagram: il token dura 60 giorni e si rinnova solo se ha almeno 24 ore: lo rinnoviamo a ogni giro.
  # Il token passa a curl dallo standard input, così non compare nell'elenco dei processi.
  NUOVO=$(printf '%s' "$TOKEN" | curl -s --max-time 30 -G \
            --data-urlencode "grant_type=ig_refresh_token" --data-urlencode "access_token@-" \
            https://graph.instagram.com/refresh_access_token \
          | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("access_token",""))
except Exception: print("")')
  if [ -n "$NUOVO" ]; then
    security add-generic-password -a "$USER" -s "$SERVIZIO" -w "$NUOVO" -U && TOKEN="$NUOVO" && echo "Token rinnovato per altri 60 giorni"
  else
    echo "Token non rinnovato (normale se ha meno di 24 ore; se è scaduto rifallo e rilancia token-instagram.sh)"
  fi
fi

cd "$REPO" || { echo "Repository non trovato in $REPO"; exit 1; }
git fetch -q origin main || { echo "git fetch non riuscito: rete assente o permessi di GitHub"; exit 1; }
LAVORO=$(mktemp -d "${TMPDIR:-/tmp}/scopri-statistiche.XXXXXX")
pulisci() { cd "$REPO" && git worktree remove --force "$LAVORO" >/dev/null 2>&1; rm -rf "$LAVORO"; git worktree prune >/dev/null 2>&1; }
trap pulisci EXIT
git worktree add -q --detach "$LAVORO" origin/main || { echo "Cartella di lavoro non creata"; exit 1; }
cd "$LAVORO" || exit 1

if command -v uv >/dev/null 2>&1; then PY=(uv run --no-project --quiet); else PY=(python3); fi
"${PY[@]}" strumenti/statistiche.py registro || exit 1
IG_ACCESS_TOKEN="$TOKEN" "${PY[@]}" strumenti/statistiche.py api --giorni 60
ESITO=$?
[ "$ESITO" -eq 0 ] || { echo "Numeri non letti (esito $ESITO): niente da salvare"; exit "$ESITO"; }

CHI=()
[ -n "$(git config user.email)" ] || CHI=(-c "user.name=Statistiche dal Mac" -c "user.email=statistiche-mac@users.noreply.github.com")
git add registro/post.csv registro/follower.csv 2>/dev/null || git add registro/post.csv
git ${CHI[@]+"${CHI[@]}"} commit -q -m "Statistiche dal Mac: $(TZ=Europe/Rome date +%Y-%m-%d)" || { echo "Niente di nuovo da salvare"; exit 0; }
for PROVA in 1 2 3 4; do
  if git push -q origin HEAD:main; then echo "Salvato: registro/post.csv"; exit 0; fi
  sleep $((PROVA * 5))
  git fetch -q origin main && git ${CHI[@]+"${CHI[@]}"} rebase -q FETCH_HEAD
done
echo "Push non riuscito: i numeri non sono arrivati su GitHub"
exit 1
